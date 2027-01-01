# TETRA RX · DM-32UV y DM-1801 Pro

Selecciona **TETRA RX** en el [flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/flash/). Antes de escribir guarda el respaldo completo de tu equipo. En el paso de voz, descarga el ZIP de ETSI desde el enlace del instalador y selecciónalo sin descomprimir. El navegador comprueba el archivo y añade las tablas a la imagen local. También puedes omitirlo y ver solo la señalización. En cada nueva instalación se necesita el ZIP para tener voz.

En **VFO → Ajustes rápidos → 4 (Modo)** selecciona **TETRA TMO** para red o **TETRA DMO** para directo. Puedes cambiar de frecuencia, volver a FM y guardar canales desde el editor de la radio. El botón **5** abre la herramienta TETRA con la frecuencia seleccionada. Con OK puedes buscar, filtrar grupos o guardar hasta 16 memorias de la herramienta. Con # ves información adicional. Al salir vuelves al canal o VFO. El tema Bubbles usa la misma vista de recepción en color.

En el [CPS](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/), abre **Canales → TETRA**, agrega el nombre y la frecuencia RX, elige **TETRA TMO** o **TETRA DMO** y añade el canal a una zona. Los archivos CSV usan esos mismos nombres. El perfil anuncia TETRA al conectarse. Sin radio también se pueden preparar canales. Para usarlos en el equipo instala la variante **TETRA RX** actualizada. Las imágenes anteriores con la herramienta independiente no reconocen estos dos tipos de canal.

Los identificadores del codeplug son 12 para TMO y 13 para DMO. Usan una etiqueta sin parámetros y un registro base DMR de solo recepción, sin desplazamiento. Los canales TETRA quedan fuera del escaneo convencional y la doble escucha. Para buscar portadoras usa la herramienta TETRA.

Esta variante solo recibe TETRA. Bloquea PTT durante la sesión y silencia las comunicaciones cifradas. El firmware distribuido excluye tanto las tablas ETSI como el códec AMBE. El perfil conserva los modos de voz convencionales y prescinde de PPP, pasarela IP DMR y TLE. P25 Fase 2 y TX extendida siguen en sus propios perfiles. La selección de idioma incluye inglés y español.

## LoRa APRS

En el DM-32UV el flasher instala TETRA RX y LoRa APRS juntos. TETRA sigue siendo de solo recepción. La radio utiliza un único receptor de banda ancha para esos dos modos.

1. Desde un canal FM en reposo, abre **Herramientas → LoRa APRS**. Sal del escaneo, de TETRA y del modo hotspot antes de abrirlo.
2. Usa **#** para abrir las opciones. Elige 433,775 MHz, 439,9125 MHz o introduce una frecuencia personalizada. El módem usa SF12, 125 kHz y código 4/5. Ajusta el indicativo, SSID y la posición antes de enviar una baliza. El envío periódico empieza desactivado.
3. Pulsa **OK** para ver una estación. En sus detalles, **#** abre un mensaje. La herramienta comparte la bandeja APRS y guarda sus opciones al salir del menú.
4. Sal con **Atrás** para recuperar el canal. PTT queda bloqueado dentro de LoRa. El envío de datos respeta la inhibición de TX, los límites de banda y el estado de la batería. Usa únicamente frecuencias y potencias autorizadas para tu ubicación.

La selección de RF A/B sigue a la detección de la placa. LoRa lee la salida del mezclador, usa el filtro ancho y repone los registros de audio y AFC al salir. Para transmitir usa la polaridad y la escala de desviación de la variante detectada. El código se enlaza en el perfil y utiliza la clave de ajustes 0x2111. Se conserva el tamaño del registro de ajustes y el área del códec.

## Sintonía automática de APRS en FM

En **Herramientas → APRS**, selecciona la frecuencia de paquetes y activa **Recepción APRS** y **Sintonía auto. APRS**. Al quedar en reposo el receptor pasa a la frecuencia APRS. Al pulsar PTT vuelve al canal de voz con sus tonos y desplazamiento. Al apagar cualquiera de las dos opciones deja de cambiar de frecuencia. Esta función no activa las balizas.

La pantalla de estaciones muestra las coordenadas con la precisión recibida. Si se anuncia un canal de voz, permite copiarlo al VFO junto con el tono y el desplazamiento disponibles. Comprueba los valores antes de transmitir.

## Procedencia y verificación

Adaptación del código fuente de [M17Forge](https://github.com/pyopower/M17Forge) y del parche 0001-aprs-rx-auto-tune.patch. El transmisor conserva el crédito a Joachim Tapparel y gr-lora_sdr. Las pruebas de software cubren la polaridad A/B, tramas sintetizadas, mensajes y acuses, la exclusión entre receptores y el regreso al canal original. Queda por validar en un equipo físico la sensibilidad, la desviación radiada y el audio.

## Compilación y pruebas

Usa la cadena C-SKY de este repositorio y el árbol dedicado que genera el constructor.

```sh
python3 tools/build_current.py --tetra
make -C build/tetra/tests/host run-tetra check-tetra-ui run-lora
python3 build/tetra/tools/tetra_tables.py --self-test
```

Para el DM-1801 Pro usa `python3 tools/build_current.py --tetra --tetra-board dm1801pro`. Su árbol es `build/tetra-dm1801pro`, con pantalla monocroma de 128 × 64 y sin las herramientas CW y de barrido del DM-32UV. El soporte de este modelo utiliza el controlador de la revisión base fijada por este repositorio. Comprueba tu variante y conserva el respaldo de fábrica.

El receptor usa la salida de discriminador de 32 kHz de HR_C7000 y el filtro ancho de FD6818. En cada sintonía respeta el rango RX habilitado. Se reservan las claves RFKV 0x2100–0x210f y 0x2110. El receptor lee las memorias antiguas y las migra al volver a guardarlas. La imagen de inicio en 0x2000 se conserva. La búsqueda recorre cada banda en pasos de 12,5 kHz. Para buscar entre 440 y 470 MHz selecciona por separado 440–450, 450–460 y 460–470 MHz. Para liberar RAM, el receptor toma prestada la ventana del vocoder solo durante la sesión. Al terminar devuelve el módem y restablece el reloj.

Las pruebas de host usan señales generadas. Antes de considerar este port validado en RF, comprueba con señales propias el nivel, la sincronización, la voz TMO y DMO, las pérdidas de muestras y la recuperación de FM y DMR tras salir. La ecualización parte del DM-32UV. Las otras placas requieren mediciones propias.

El ajuste D-STAR del DM-32UV separa RF-A y RF-B. RF-B en RAM FM emplea BT 0.55, amplitud 1700 y la calibración FM de la placa. RF-A conserva su pulso y escala. La prueba de muestras de RF-B espera 940 y −1532. Gracias a 9V1BF por la validación previa de la forma de onda. Las opciones de banco `--extended-fm` y `--extended-tx` de 200–350 MHz se mantienen separadas, con los límites de excitación y el control de calibración y PLL del perfil multimodo.

## Procedencia

Adaptación e integración de lyra XE1POC a partir de [M17Forge de pyopower y colaboradores](https://github.com/pyopower/M17Forge/tree/3e383b9e04e423e4b1b18edf9c8d66117c0fd8e0) y [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry). Se conservan atribuciones y licencias de archivo, incluidos mbelib-neo de arancormonk (ACELP, GPL-2.0-or-later) y tetra-kit (Reed–Muller, GPL-3.0). La integración completa se distribuye bajo la GPL del repositorio. El tema reutiliza la interfaz Bubbles del proyecto y las paletas de W5ADH.
