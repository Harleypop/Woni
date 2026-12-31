plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Número da versão: o GitHub Actions passa o número do build (VERSAO_BUILD).
val build = (System.getenv("VERSAO_BUILD") ?: "1").toInt()

android {
    namespace = "com.sharkdownloader.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.sharkdownloader.app"
        minSdk = 24
        targetSdk = 34
        versionCode = build
        versionName = "1.11.$build"
    }

    // Assinatura fixa (para o Android aceitar atualizar por cima): vem dos secrets do GitHub
    // ANDROID_KEYSTORE_BASE64 e ANDROID_KEYSTORE_SENHA. Sem eles, usa a chave de debug do build.
    val chave = System.getenv("ANDROID_KEYSTORE_ARQUIVO")?.let { file(it) }?.takeIf { it.exists() }
    signingConfigs {
        if (chave != null) create("fixa") {
            storeFile = chave
            storePassword = System.getenv("ANDROID_KEYSTORE_SENHA")
            keyAlias = "shark"
            keyPassword = System.getenv("ANDROID_KEYSTORE_SENHA")
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = if (chave != null) signingConfigs.getByName("fixa") else signingConfigs.getByName("debug")
        }
    }

    splits {
        abi {
            isEnable = true
            reset()
            include("arm64-v8a", "armeabi-v7a")
            isUniversalApk = false
        }
    }

    packaging {
        // O yt-dlp (Python) e o ffmpeg rodam como binários: precisam ficar extraídos no aparelho.
        jniLibs.useLegacyPackaging = true
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
}

dependencies {
    implementation("io.github.junkfood02.youtubedl-android:library:0.18.1")
    implementation("io.github.junkfood02.youtubedl-android:ffmpeg:0.18.1")
    implementation("androidx.core:core-ktx:1.13.1")
}
