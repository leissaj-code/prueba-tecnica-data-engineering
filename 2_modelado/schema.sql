CREATE TABLE dim_clientes (
    id_cliente  NVARCHAR(10)  PRIMARY KEY,
    nombre      NVARCHAR(200) NOT NULL
);

CREATE TABLE dim_fecha (
    id_fecha    INT PRIMARY KEY,
    fecha       DATE NOT NULL,
    anio        SMALLINT,
    mes         TINYINT,
    dia         TINYINT,
    nombre_mes  NVARCHAR(20)
);

CREATE TABLE dim_productos (
    id_producto  INT IDENTITY(1,1) PRIMARY KEY,
    descripcion  NVARCHAR(200) NOT NULL
);

CREATE TABLE fact_ventas (
    id_factura   NVARCHAR(20)   PRIMARY KEY,
    id_cliente   NVARCHAR(10)   REFERENCES dim_clientes(id_cliente),
    id_fecha     INT            REFERENCES dim_fecha(id_fecha),
    id_producto  INT            REFERENCES dim_productos(id_producto),
    cantidad     INT,
    unit_price   DECIMAL(18,2),
    monto        DECIMAL(18,2)  NOT NULL,
    estado_pago  NVARCHAR(20),
    created_at   DATETIME       DEFAULT GETDATE()
);