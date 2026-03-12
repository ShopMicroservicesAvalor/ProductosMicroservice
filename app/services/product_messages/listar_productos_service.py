import logging
from models.producto import ProductoModel
from services.producto_service import get_all_productos

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def procesar_mensaje_listar_productos(db, skip, limit, activo):

    try:
        logger.info("🔍 Listando productos...")

        response = None
        productos = get_all_productos(db, skip=skip, limit=limit, activo=activo)

        # Convertir a diccionarios
        resultado = []
        for p in productos:
            resultado.append(
                {
                    "id": str(p.id),
                    "nombre": p.nombre,
                    "precio": p.precio,
                    "stock": p.stock,
                    "activo": p.activo,
                }
            )

        total_registros = db.query(ProductoModel).count()

        response = {
            "status": "success",
            "data": resultado,
            "pagination": {
                "page": (skip // limit) + 1,  # Página actual
                "per_page": limit,  # Registros por página
                "total": total_registros,  # Total de registros
                "pages": (total_registros + limit - 1) // limit,  # Total de páginas
            },
        }

        return response

    except Exception as e:
        logger.error(f"Error al listar productos: {str(e)}")
        raise Exception(f"Error al listar productos detalles: {str(e)}")


def procesar_mensaje_get_producto_by_id(db, producto_id):
    try:
        logger.info(f"🔍 Buscando producto ID: {producto_id}")
        producto = (
            db.query(ProductoModel).filter(ProductoModel.id == producto_id).first()
        )

        if producto:
            response = {
                "status": "success",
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

        return response

    except Exception as e:
        logger.error(f"Error al buscar producto: {str(e)}")
        raise Exception(f"Error al buscar producto: {str(e)}")
