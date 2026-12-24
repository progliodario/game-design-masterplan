plugins {
    id("com.android.library")
    id("org.jetbrains.kotlin.android")
}

val pluginName = "LifeSimulationAndroidKernel"
val pluginPackageName = "com.proglio.lifesimulationworld.android"
val bundleVersion = System.getenv("LIFE_SIM_BUNDLE_VERSION") ?: System.getenv("GITHUB_SHA") ?: "local"

android {
    namespace = pluginPackageName
    compileSdk = 36
    ndkVersion = "27.3.13750724"

    defaultConfig {
        minSdk = 24
        ndk { abiFilters.add("arm64-v8a") }
        manifestPlaceholders["godotPluginName"] = pluginName
        manifestPlaceholders["godotPluginPackageName"] = pluginPackageName
        buildConfigField("String", "GODOT_PLUGIN_NAME", "\"\${pluginName}\"")
        buildConfigField("String", "BUNDLE_VERSION", "\"\${bundleVersion}\"")
        externalNativeBuild {
            cmake { cppFlags("-std=c++17 -fexceptions -frtti") }
        }
    }

    buildFeatures { buildConfig = true }

    externalNativeBuild {
        cmake {
            path = file("src/main/cpp/CMakeLists.txt")
            version = "3.22.1"
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlin {
        compilerOptions {
            jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
        }
    }
}

dependencies {
    implementation("org.godotengine:godot:4.8.0.stable")
}
