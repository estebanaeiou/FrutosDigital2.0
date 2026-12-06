# Cómo compilar la app de Android

Este proyecto no se pudo compilar aquí: la máquina donde se preparó no tiene
Android Studio ni el SDK de Android instalados, y `dl.google.com` / Maven
Central (de donde Gradle baja el SDK y las dependencias) no son alcanzables
desde este entorno. El proyecto quedó escrito completo y lo compila Android
Studio, que baja el SDK él mismo la primera vez que abre el proyecto.

Falta además el `.jar` del envoltorio de Gradle (`gradle/wrapper/gradle-wrapper.jar`):
es un archivo binario y no se puede escribir a mano. Android Studio lo genera
solo al abrir el proyecto. Si compilas por línea de comandos en lugar de con
Android Studio, corre primero `gradle wrapper` con un Gradle instalado aparte.

## 1. Instalar Android Studio

1. Descarga Android Studio desde `developer.android.com/studio` e instálalo.
2. Ábrelo. En el asistente de bienvenida, deja que instale el SDK y el
   emulador que te proponga por defecto.

## 2. Abrir el proyecto

1. En Android Studio: **File → Open** y selecciona la carpeta `android/`
   (esta carpeta, la que contiene este archivo).
2. Espera a que termine la sincronización de Gradle (barra de progreso
   abajo). La primera vez baja el SDK, el AGP (Android Gradle Plugin) y las
   dependencias — puede tardar varios minutos.
3. Si Android Studio propone **actualizar el AGP** (Android Gradle Plugin),
   acepta la actualización: las versiones que trae este proyecto
   (AGP 8.5.2, Gradle 8.7, Kotlin 1.9.24, `compileSdk 34`) son las que se
   conocían al generarlo; conviene confirmarlas contra lo vigente cuando
   abras el proyecto, porque Android Studio sabe mejor que este archivo qué
   versión es la actual en ese momento.

## 3. Probar en un emulador o teléfono

1. Con el proyecto sincronizado, botón **▶ Run** (o Shift+F10).
2. Elige un emulador (Android Studio te deja crear uno la primera vez) o un
   teléfono conectado por USB con la depuración USB activada.
3. La app debe abrir mostrando el capítulo 1 de la edición, funcionando
   igual que en el navegador — sin necesidad de conexión, porque el sitio
   entero va empaquetado dentro de la app (`app/src/main/assets/frutos/`) y
   el manifiesto de Android **no pide permiso de Internet a propósito**.

## 4. Generar la clave de firma (una sola vez, y guárdala para siempre)

Play Store exige que todas las versiones futuras de la app estén firmadas
con la misma clave. Si la pierdes, no podrás volver a actualizar esa app en
Play Store — tendrías que publicarla como una app nueva.

1. **Build → Generate Signed Bundle / APK…**
2. Elige **Android App Bundle** (es el formato que pide Play Store).
3. **Create new…** para crear una clave nueva:
   - Ruta del archivo `.jks`: guárdalo fuera de este proyecto, en un lugar
     que respaldes (no se sube a git ni a ningún repositorio).
   - Contraseña de la clave y del almacén: anótalas en un gestor de
     contraseñas. Sin ellas no puedes volver a firmar la app.
   - Datos del certificado: nombre, organización — pueden ser los tuyos o
     los de la edición; no son visibles para quien instala la app.
4. Guarda esa contraseña y ese archivo `.jks` en un lugar seguro y con
   respaldo. Es la pieza más difícil de recuperar de todo este proceso.

## 5. Compilar el AAB firmado

1. Sigue el asistente de **Generate Signed Bundle** hasta el final,
   eligiendo la variante **release**.
2. Android Studio deja el archivo en
   `android/app/release/app-release.aab`.
3. Ese es el archivo que subes a Play Console — no el APK de depuración que
   generó el botón Run en el paso 3.

## 6. Publicar en Play Console

1. Crea una cuenta de desarrollador en `play.google.com/console` (cuota
   única de registro; revisa el monto vigente en la página, cambia con el
   tiempo).
2. **Crear app**: nombre "Frutos de mi tierra", categoría Libros y
   referencia o similar, gratuita.
3. Completa la ficha de la tienda: descripción, capturas de pantalla (usa
   el emulador o tu teléfono, en modo claro y oscuro si quieres mostrar
   ambos), ícono (ya está en `app/src/main/res/mipmap-anydpi-v26/`),
   clasificación de contenido, política de privacidad (aunque la app no
   recoge datos — sin permiso de Internet no puede — Play Console la pide
   igual; una página corta que lo diga es suficiente) y el formulario de
   seguridad de datos (puedes marcar "no se recopilan datos": el manifiesto
   sin permiso de Internet lo respalda).
4. Sube el `app-release.aab` del paso 5 en **Producción** (o primero en
   **Prueba interna** para probarlo vos mismo antes de que lo vea nadie
   más).
5. Si la cuenta es personal (no de organización), Play exige antes de
   publicar en producción: **doce evaluadores durante catorce días
   continuos** en la pista de prueba. Revisa el requisito vigente en
   Play Console al momento de publicar — esta cifra puede cambiar.
6. Cada año, cuando Play suba el nivel de API mínimo exigido, hay que
   volver a compilar (subir `targetSdk` en `app/build.gradle` y recompilar)
   y volver a subir un AAB nuevo — la app no se actualiza sola.

## Antes de publicar: decisiones que te tocan a vos

- **`applicationId`** (`com.frutosdigital.edicion` en `app/build.gradle`):
  es el identificador permanente de la app en Play Store — no se puede
  cambiar después de publicar. Cámbialo antes del primer AAB si querés otro
  (por ejemplo con el dominio de la Universidad de Antioquia).
- **Una app con biblioteca de ediciones, o una app por texto**: este
  proyecto sirve una sola edición (`assets/frutos/`). Si en el futuro vas a
  publicar más ediciones críticas, conviene decidir ahora si van todas en
  esta misma app (agregando cada una como otra carpeta en `assets/` y otro
  `addPathHandler`) o cada una en su propia app — la primera opción evita
  repetir todo el trámite de Play Console por cada edición nueva.
- **GitHub Pages como alternativa**: publicar el sitio (`index.html` y
  archivos vecinos) en GitHub Pages es más simple que Play Store — no pide
  cuenta de desarrollador, revisión ni evaluadores, y el manifest/service
  worker ya preparados lo dejan instalable como PWA directamente desde el
  navegador. Vale la pena tenerlo andando primero y decidir la tienda
  después, como un paso aparte.
