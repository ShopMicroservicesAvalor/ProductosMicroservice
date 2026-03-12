from models.producto import ProductoModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def procesar_mensaje_crear_producto(db, datos):
    try:
        logger.info(f"🔍 Creando producto: {datos}")
        nuevo_producto = ProductoModel(
            nombre=datos.get("nombre"),
            precio=datos.get("precio"),
            stock=datos.get("stock", 0),
            activo=datos.get("activo", True),
        )

        db.add(nuevo_producto)
        db.commit()
        db.refresh(nuevo_producto)

        response = {
            "status": "success",
            "message": "Producto creado correctamente",
            "data": {
                "id": str(nuevo_producto.id),
                "nombre": nuevo_producto.nombre,
                "precio": nuevo_producto.precio,
                "stock": nuevo_producto.stock,
                "activo": nuevo_producto.activo,
            },
        }

        return response

    except Exception as e:
        logger.error(f"Error al crear producto: {str(e)}")
        raise Exception(f"Error al crear producto: {str(e)}")
