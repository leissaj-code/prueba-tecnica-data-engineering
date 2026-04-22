# Prueba Técnica — Data Engineering

## ¿De qué trata este proyecto?

Construí una solución completa de datos que arranca desde un archivo CSV con 10,000 registros de facturas (con errores de calidad) y lo lleva hasta un dashboard interactivo. El flujo cubre cuatro etapas: limpiar los datos, guardarlos en una base de datos, exponer consultas por API y visualizarlos.

---

## Herramientas que usé

Usé **Python 3.13** como lenguaje principal porque es el estándar para trabajar con datos y tiene todo lo que necesitaba sin instalar otras cosas. Para la base de datos elegí **SQL Server** porque ya lo tenía instalado y ya tengo dominio del mismo, soporta conexión de Windows sin contraseña. La API la hice con **FastAPI** porque genera documentación automáticamente y es muy sencillo de levantar. El dashboard lo construí con **Dash + Plotly**, que permite hacer gráficas interactivas en Python puro sin salirse del stack.

---

## Paso 1 — Limpieza del CSV (`1_ingesta/limpieza.py`)

El archivo original venía con varios problemas. Estos son los que encontré y cómo los resolví:

**Fechas en formatos distintos**
Algunas estaban como `DD/MM/YYYY`, otras como `MM-DD-YYYY`, y algunas eran fechas imposibles por decirlo asi, como `2023-13-22` (no existe el mes 13). Todas se convirtieron al formato estándar `YYYY-MM-DD`. Las que no se podían convertir quedaron como vacías y se descartaron.

**Precios con texto mezclado**
La columna `unit_price` tenía cosas como `$1,200`, `USD 850.00` o `1.200,00`. Se limpió con una expresión regular que quitó los símbolos, comas y espacios, y luego se convirtió a número decimal.

**Nombres de clientes escritos diferente**
`"Juan García"`, `"JUAN GARCIA"` y `"juan garcia"` son el mismo cliente pero el sistema los trataba diferente. Se normalizaron todos a mayúsculas y sin espacios dobles.

**Estados de pago inconsistentes**
El campo `status` venía como `paid`, `Paid`, `PAID`. Se uniformó todo a mayúsculas.

**Facturas duplicadas**
Había filas repetidas con el mismo `invoice_id`. Se conservó solo la primera aparición.

**Filas incompletas**
Se eliminaron los registros que no tenían `invoice_id`, `customer_id` o `total`, porque sin esos datos no me servian en si.

**Resultado:** el archivo `data/data_limpia.csv` con los datos listos para cargar.

---

## Paso 2 — Base de datos (`2_modelado/`)

Diseñé un esquema de tipo **estrella**, que es la forma estándar de organizar datos para análisis. La idea que tuve es tener una tabla central con los números de ventas y tablas separadas con los detalles de clientes, fechas y productos.

### Tablas y tipos de datos

**`dim_clientes`** guarda el catálogo de clientes. El `id_cliente` es `NVARCHAR(10)` porque los IDs vienen como texto del tipo `C-100` y no pueden ser número. El `nombre` es `NVARCHAR(200)` para dar espacio a nombres largos de empresa o persona.

**`dim_fecha`** es el calendario. El `id_fecha` es `INT` porque se genera como `YYYYMMDD` (por ejemplo `20230415`), que cabe perfecto en un entero. La columna `fecha` es `DATE` porque solo necesitamos la fecha, sin hora. `anio` es `SMALLINT` porque es un número pequeño (2023, 2024) que no necesita un INT completo. `mes` y `dia` son `TINYINT` porque sus valores máximos son 12 y 31 respectivamente, y ese es el tipo más pequeño disponible. `nombre_mes` es `NVARCHAR(20)` para guardar el texto del mes.

**`dim_productos`** guarda el catálogo de productos. El `id_producto` es `INT IDENTITY`, lo que significa que SQL Server lo genera automáticamente (1, 2, 3...) porque el CSV original no trae un ID de producto. La `descripcion` es `NVARCHAR(200)` porque el texto puede ser largo.

**`fact_ventas`** es la tabla principal con todas las transacciones. El `id_factura` es `NVARCHAR(20)` porque las facturas vienen como `INV-00001`, no son números. `id_cliente`, `id_fecha` e `id_producto` son llaves foráneas que apuntan a sus respectivas dimensiones. `cantidad` es `INT` porque no se venden medias unidades. `unit_price` y `monto` son `DECIMAL(18,2)` porque se usan dos decimales y se elige DECIMAL en lugar de FLOAT para evitar errores de redondeo al sumar muchas filas. `estado_pago` es `NVARCHAR(20)` para guardar los valores PAID, PENDING, CANCELLED o REFUNDED. `created_at` es `DATETIME` y se llena automáticamente con la fecha y hora de inserción.

El script `carga.py` borra y vuelve a llenar las tablas cada vez que corre, respetando el orden de las llaves foráneas (primero dimensiones, luego hechos). Esto permite volver a correrlo sin errores si los datos cambian.

---

## Paso 3 — API REST (`3_api/main.py`)

La API responde en `http://localhost:8000` y tiene dos endpoints disponibles. `GET /ventas/por-mes` devuelve la suma de ventas agrupada por mes y año. `GET /clientes/top5` devuelve los 5 clientes que más han comprado en total.

La documentación interactiva, donde se puede probar cada endpoint directamente desde el navegador, está en `http://localhost:8000/docs`.

---

## Paso 4 — Dashboard (`4_dashboard/dashboard.py`)

El dashboard corre en `http://localhost:8050` y tiene dos gráficas: una línea de tendencia que muestra cómo fueron las ventas mes a mes, y un gráfico de barras que muestra cuánto debe cada cliente con facturas en estado `PENDING`.

---

## Requisitos para que funcione

- Python 3.9 o superior
- SQL Server instalado localmente con autenticación de Windows activada
- ODBC Driver 17 for SQL Server (en caso de no tenerlo lo podemos encontrar gratis desde el sitio de Microsoft)

---

## Instalación

```bash
pip install pandas sqlalchemy pyodbc fastapi uvicorn dash plotly
```

---

## Cómo correrlo, paso a paso

```bash
# 1. Limpiar el CSV original y generar data_limpia.csv
python 1_ingesta/limpieza.py

# 2. Crear la base de datos "prueba_tecnica" en SQL Server
#    y luego crear las tablas con este comando:
sqlcmd -S localhost -d prueba_tecnica -i 2_modelado/schema.sql

# 3. Cargar los datos limpios en las tablas
python 2_modelado/carga.py

# 4. Levantar la API (queda corriendo en http://localhost:8000)
uvicorn 3_api.main:app --reload
# en caso del que el primero no funcione
python -m uvicorn 3_api.main:app --reload

# 5. Levantar el dashboard (queda corriendo en http://localhost:8050)
python 4_dashboard/dashboard.py
```

> **Nota:** Los pasos 4 y 5 necesitan ventanas de terminal separadas porque cada uno queda escuchando.

---

## Decisiones que tomé y por qué

**Esquema estrella en lugar de una sola tabla grande**
Separar clientes, fechas y productos en sus propias tablas hace que las consultas de análisis sean más rápidas y más fáciles de leer. Si mañana hay que agregar más datos de clientes, se modifica solo `dim_clientes` sin tocar las ventas.

**DECIMAL(18,2) para todos los montos**
Los tipos FLOAT y REAL guardan los números de forma aproximada, lo que puede generar diferencias de centavos al sumar muchas filas. DECIMAL guarda el número exacto, lo cual es importante cuando se habla de dinero.

**Conexión de Windows (sin usuario ni contraseña en el código)**
La cadena de conexión usa autenticación de Windows para no dejar credenciales escritas en el código. Si esto se desplegara en producción, las credenciales irían en variables de entorno para no exponerlas.

**FastAPI en lugar de Flask**
FastAPI genera automáticamente la documentación en `/docs` sin necesidad de instalar nada extra. También valida los datos de respuesta automáticamente. Con Flask habría que hacer todo eso a mano.

---
