package com.proglio.lifesimulationworld.android

import android.util.Base64
import android.util.Log
import org.godotengine.godot.Godot
import org.godotengine.godot.plugin.GodotPlugin
import org.godotengine.godot.plugin.UsedByGodot
import java.io.File
import java.io.FileOutputStream
import java.security.SecureRandom

class SimulationBridgePlugin(godot: Godot) : GodotPlugin(godot) {
    companion object {
        private const val TAG = "LifeSimAndroidKernel"
        private const val RUNTIME_VERSION = "3.13.18"

        init {
            System.loadLibrary("python3.13")
            System.loadLibrary("lifesim_android")
        }
    }

    private var runtimeStarted = false

    override fun getPluginName(): String = "LifeSimulationAndroidKernel"

    @Synchronized
    @UsedByGodot
    fun initializeRuntime(): Boolean {
        if (runtimeStarted) return true
        return try {
            val context = getActivity()?.applicationContext ?: return false
            val runtimeHome = File(context.filesDir, "lifesim-python-runtime")
            val sourceHome = File(context.filesDir, "lifesim-python-app")
            val marker = File(context.filesDir, ".lifesim-python-${BuildConfig.BUNDLE_VERSION}")
            val runtimeReady = marker.isFile &&
                File(runtimeHome, "lib/python3.13/os.py").isFile &&
                File(sourceHome, "simulation_host.py").isFile
            if (!runtimeReady) {
                runtimeHome.deleteRecursively()
                sourceHome.deleteRecursively()
                copyAssetTree("python-runtime", runtimeHome)
                copyAssetTree("python-app", sourceHome)
                marker.writeText(RUNTIME_VERSION)
            }
            val saves = File(context.filesDir, "saves")
            if (!saves.exists() && !saves.mkdirs()) {
                error("Unable to create the app-private SaveStore directory")
            }
            val tokenBytes = ByteArray(32)
            SecureRandom().nextBytes(tokenBytes)
            val token = Base64.encodeToString(
                tokenBytes,
                Base64.URL_SAFE or Base64.NO_WRAP or Base64.NO_PADDING
            )
            runtimeStarted = nativeInitialize(
                runtimeHome.absolutePath,
                sourceHome.absolutePath,
                saves.absolutePath,
                token
            )
            if (!runtimeStarted) Log.e(TAG, "Embedded CPython initialization failed")
            runtimeStarted
        } catch (exception: Exception) {
            Log.e(TAG, "Unable to prepare the embedded SimulationBridge runtime", exception)
            false
        }
    }

    @Synchronized
    @UsedByGodot
    fun request(method: String, paramsJson: String): String {
        if (!runtimeStarted) {
            return """{"id":null,"ok":false,"error":{"code":"runtime_offline","message":"Embedded SimulationBridge is not initialized"}}"""
        }
        return nativeRequest(method, paramsJson)
    }

    @Synchronized
    @UsedByGodot
    fun shutdownRuntime(): Boolean {
        if (!runtimeStarted) return true
        val stopped = nativeShutdown()
        runtimeStarted = false
        return stopped
    }

    private fun copyAssetTree(assetPath: String, destination: File) {
        val assets = getActivity()?.assets ?: error("Godot activity is not available")
        val children = assets.list(assetPath) ?: emptyArray()
        if (children.isNotEmpty()) {
            if (!destination.exists() && !destination.mkdirs()) {
                error("Unable to create directory: ${destination.absolutePath}")
            }
            for (child in children) {
                copyAssetTree("$assetPath/$child", File(destination, child))
            }
            return
        }
        destination.parentFile?.let {
            if (!it.exists() && !it.mkdirs()) error("Unable to create directory: ${it.absolutePath}")
        }
        assets.open(assetPath).use { input ->
            FileOutputStream(destination).use { output -> input.copyTo(output) }
        }
    }

    private external fun nativeInitialize(
        runtimeHome: String,
        sourceHome: String,
        dataDirectory: String,
        token: String
    ): Boolean

    private external fun nativeRequest(method: String, paramsJson: String): String
    private external fun nativeShutdown(): Boolean
}
