#include <Python.h>
#include <jni.h>
#include <android/log.h>

#include <cstdint>
#include <cstring>
#include <mutex>
#include <string>

namespace {
constexpr const char *kTag = "LifeSimAndroidKernel";
PyObject *g_application = nullptr;
bool g_python_initialized = false;
std::string g_session_token;
std::uint64_t g_request_id = 0;
std::mutex g_runtime_mutex;

void log_error(const char *message) {
    __android_log_print(ANDROID_LOG_ERROR, kTag, "%s", message);
}

void log_python_error(const char *context) {
    if (!PyErr_Occurred()) {
        log_error(context);
        return;
    }
    PyObject *type = nullptr;
    PyObject *value = nullptr;
    PyObject *traceback = nullptr;
    PyErr_Fetch(&type, &value, &traceback);
    PyErr_NormalizeException(&type, &value, &traceback);
    PyObject *rendered = value ? PyObject_Str(value) : nullptr;
    const char *detail = rendered ? PyUnicode_AsUTF8(rendered) : nullptr;
    __android_log_print(ANDROID_LOG_ERROR, kTag, "%s: %s", context, detail ? detail : "unknown Python error");
    Py_XDECREF(rendered);
    Py_XDECREF(type);
    Py_XDECREF(value);
    Py_XDECREF(traceback);
    PyErr_Clear();
}

std::string from_java_string(JNIEnv *env, jstring value) {
    if (value == nullptr) return {};
    const char *chars = env->GetStringUTFChars(value, nullptr);
    if (chars == nullptr) return {};
    std::string result(chars);
    env->ReleaseStringUTFChars(value, chars);
    return result;
}

bool append_search_path(PyConfig *config, const std::string &path) {
    wchar_t *wide_path = Py_DecodeLocale(path.c_str(), nullptr);
    if (wide_path == nullptr) return false;
    const PyStatus status = PyWideStringList_Append(&config->module_search_paths, wide_path);
    PyMem_RawFree(wide_path);
    return !PyStatus_Exception(status);
}

bool create_application(const std::string &data_directory, const std::string &token) {
    PyObject *module = PyImport_ImportModule("simulation_host");
    if (module == nullptr) {
        log_python_error("Unable to import simulation_host");
        return false;
    }
    PyObject *application_class = PyObject_GetAttrString(module, "BridgeApplication");
    Py_DECREF(module);
    if (application_class == nullptr) {
        log_python_error("BridgeApplication class is missing");
        return false;
    }
    PyObject *application = PyObject_CallFunction(
        application_class, "sss", data_directory.c_str(), token.c_str(), "in-process"
    );
    Py_DECREF(application_class);
    if (application == nullptr) {
        log_python_error("Unable to construct the in-process BridgeApplication");
        return false;
    }
    Py_XDECREF(g_application);
    g_application = application;
    g_session_token = token;
    return true;
}

PyObject *make_request(const char *method, PyObject *params) {
    PyObject *request = PyDict_New();
    if (request == nullptr) return nullptr;
    PyObject *request_id = PyLong_FromUnsignedLongLong(++g_request_id);
    PyObject *token = PyUnicode_FromString(g_session_token.c_str());
    PyObject *method_value = PyUnicode_FromString(method);
    const bool failed =
        request_id == nullptr || token == nullptr || method_value == nullptr ||
        PyDict_SetItemString(request, "id", request_id) != 0 ||
        PyDict_SetItemString(request, "token", token) != 0 ||
        PyDict_SetItemString(request, "method", method_value) != 0 ||
        PyDict_SetItemString(request, "params", params) != 0;
    Py_XDECREF(request_id);
    Py_XDECREF(token);
    Py_XDECREF(method_value);
    if (failed) {
        Py_DECREF(request);
        return nullptr;
    }
    return request;
}
} // namespace

extern "C" JNIEXPORT jboolean JNICALL
Java_com_proglio_lifesimulationworld_android_SimulationBridgePlugin_nativeInitialize(
    JNIEnv *env, jobject, jstring runtime_home_value, jstring source_home_value,
    jstring data_directory_value, jstring token_value) {
    std::lock_guard<std::mutex> lock(g_runtime_mutex);
    const std::string runtime_home = from_java_string(env, runtime_home_value);
    const std::string source_home = from_java_string(env, source_home_value);
    const std::string data_directory = from_java_string(env, data_directory_value);
    const std::string token = from_java_string(env, token_value);
    if (runtime_home.empty() || source_home.empty() || data_directory.empty() || token.size() < 24) {
        log_error("Invalid embedded runtime paths or session token");
        return JNI_FALSE;
    }

    if (!g_python_initialized) {
        PyConfig config;
        PyConfig_InitIsolatedConfig(&config);
        config.use_environment = 0;
        config.user_site_directory = 0;
        config.site_import = 0;
        config.install_signal_handlers = 0;
        config.write_bytecode = 0;
        config.module_search_paths_set = 1;

        PyStatus status = PyConfig_SetBytesString(&config, &config.home, runtime_home.c_str());
        const std::string stdlib = runtime_home + "/lib/python3.13";
        const std::string dynload = stdlib + "/lib-dynload";
        if (!PyStatus_Exception(status) &&
            (!append_search_path(&config, stdlib) ||
             !append_search_path(&config, dynload) ||
             !append_search_path(&config, source_home))) {
            status = PyStatus_Error("unable to configure embedded CPython module search paths");
        }
        if (PyStatus_Exception(status)) {
            log_error(status.err_msg ? status.err_msg : "CPython configuration failed");
            PyConfig_Clear(&config);
            return JNI_FALSE;
        }

        status = Py_InitializeFromConfig(&config);
        PyConfig_Clear(&config);
        if (PyStatus_Exception(status)) {
            log_error(status.err_msg ? status.err_msg : "CPython initialization failed");
            return JNI_FALSE;
        }
        g_python_initialized = true;
        if (!create_application(data_directory, token)) {
            PyEval_SaveThread();
            return JNI_FALSE;
        }
        PyEval_SaveThread();
        return JNI_TRUE;
    }

    const PyGILState_STATE gil = PyGILState_Ensure();
    const bool created = create_application(data_directory, token);
    PyGILState_Release(gil);
    return created ? JNI_TRUE : JNI_FALSE;
}

extern "C" JNIEXPORT jstring JNICALL
Java_com_proglio_lifesimulationworld_android_SimulationBridgePlugin_nativeRequest(
    JNIEnv *env, jobject, jstring method_value, jstring params_json_value) {
    std::lock_guard<std::mutex> lock(g_runtime_mutex);
    if (!g_python_initialized || g_application == nullptr) {
        return env->NewStringUTF("{\"id\":null,\"ok\":false,\"error\":{\"code\":\"runtime_offline\",\"message\":\"Embedded SimulationBridge is not initialized\"}}");
    }
    const std::string method = from_java_string(env, method_value);
    const std::string params_json = from_java_string(env, params_json_value);
    if (method.empty() || method.size() > 64 || params_json.size() > 262144) {
        return env->NewStringUTF("{\"id\":null,\"ok\":false,\"error\":{\"code\":\"invalid_request\",\"message\":\"method or parameters are invalid\"}}");
    }

    const PyGILState_STATE gil = PyGILState_Ensure();
    PyObject *json_module = PyImport_ImportModule("json");
    PyObject *params = json_module ? PyObject_CallMethod(json_module, "loads", "s", params_json.c_str()) : nullptr;
    PyObject *request = params ? make_request(method.c_str(), params) : nullptr;
    PyObject *response = request ? PyObject_CallMethod(g_application, "dispatch", "O", request) : nullptr;
    PyObject *serialized = json_module && response ? PyObject_CallMethod(json_module, "dumps", "O", response) : nullptr;
    const char *encoded = serialized ? PyUnicode_AsUTF8(serialized) : nullptr;
    jstring result = nullptr;
    if (encoded != nullptr && std::strlen(encoded) <= 4 * 1024 * 1024) {
        result = env->NewStringUTF(encoded);
    } else {
        log_python_error("Embedded SimulationBridge request failed");
        result = env->NewStringUTF("{\"id\":null,\"ok\":false,\"error\":{\"code\":\"internal_error\",\"message\":\"embedded SimulationBridge request failed\"}}");
    }
    Py_XDECREF(serialized);
    Py_XDECREF(response);
    Py_XDECREF(request);
    Py_XDECREF(params);
    Py_XDECREF(json_module);
    PyGILState_Release(gil);
    return result;
}

extern "C" JNIEXPORT jboolean JNICALL
Java_com_proglio_lifesimulationworld_android_SimulationBridgePlugin_nativeShutdown(
    JNIEnv *, jobject) {
    std::lock_guard<std::mutex> lock(g_runtime_mutex);
    if (!g_python_initialized || g_application == nullptr) return JNI_TRUE;
    const PyGILState_STATE gil = PyGILState_Ensure();
    Py_XDECREF(g_application);
    g_application = nullptr;
    g_session_token.clear();
    PyGILState_Release(gil);
    // Keep the process-wide interpreter alive; Android may recreate the game
    // activity and initialize a fresh SaveStore host before process teardown.
    return JNI_TRUE;
}

JNIEXPORT jint JNICALL JNI_OnLoad(JavaVM *, void *) {
    return JNI_VERSION_1_6;
}
