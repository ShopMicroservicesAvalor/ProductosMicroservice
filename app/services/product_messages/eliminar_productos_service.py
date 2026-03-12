from models.producto import ProductoModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def procesar_mensaje_eliminar_producto(db, id):
    try:
        producto = db.query(ProductoModel).filter(ProductoModel.id == id).first()

        if producto:
            db.delete(producto)
            db.commit()
            response = {
                "status": "success",
                "message": "Producto eliminado correctamente",
            }
        else:
            response = {"status": "error", "message": "Producto no encontrado"}

    except Exception as e:
        raise Exception(f"Error al eliminar producto: {str(e)}")
