import dash
from dash import dcc, html
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine

# Conexión a la base de datos
engine = create_engine(
    "mssql+pyodbc://@localhost/prueba_tecnica"
    "?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

# Datos
ventas = pd.read_sql("""
    SELECT f.anio, f.mes, f.nombre_mes, SUM(v.monto) AS total
    FROM fact_ventas v JOIN dim_fecha f ON v.id_fecha = f.id_fecha
    GROUP BY f.anio, f.mes, f.nombre_mes ORDER BY f.anio, f.mes
""", engine)
ventas["periodo"] = ventas["anio"].astype(str) + "-" + ventas["mes"].astype(str).str.zfill(2)

pendientes = pd.read_sql("""
    SELECT c.nombre, SUM(v.monto) AS monto_pendiente
    FROM fact_ventas v JOIN dim_clientes c ON v.id_cliente = c.id_cliente
    WHERE v.estado_pago = 'PENDING'
    GROUP BY c.nombre ORDER BY monto_pendiente DESC
""", engine)

# App
app = dash.Dash(__name__)
app.layout = html.Div([
    html.H1("Dashboard de Ventas", style={"textAlign": "center"}),

    html.H3("Tendencia Histórica de Ventas"),
    dcc.Graph(figure=px.line(ventas, x="periodo", y="total",
                             title="Ventas Totales por Mes")),

    html.H3("Monto Pendiente de Cobro por Cliente"),
    dcc.Graph(figure=px.bar(pendientes, x="nombre", y="monto_pendiente",
                            title="Deudores", color="monto_pendiente"))
])

if __name__ == "__main__":
    app.run(debug=True)