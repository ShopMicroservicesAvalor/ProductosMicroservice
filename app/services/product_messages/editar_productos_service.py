from models.producto import ProductoModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def procesar_mensaje_editar_producto(db, id, datos):
    try:
        producto = db.query(ProductoModel).filter(ProductoModel.id == id).first()

        if producto:
            if "nombre" in datos:
                producto.nombre = datos["nombre"]
            if "precio" in datos:
                producto.precio = datos["precio"]
                if "stock" in datos:
                    producto.stock = datos["stock"]
                if "activo" in datos:
                    producto.activo = datos["activo"]

                db.commit()
                db.refresh(producto)

                response = {
                    "status": "success",
                    "message": "Producto actualizado correctamente",
                    "data": {
                        "id": str(producto.id),
                        "nombre": producto.nombre,
                        "precio": producto.precio,
                        "stock": producto.stock,
                        "activo": producto.activo,
                    },
                }
        else:
            response = {"status": "error", "message": "Producto no encontrado"}

    except Exception as e:
        raise Exception(f"Error al editar producto: {str(e)}")
