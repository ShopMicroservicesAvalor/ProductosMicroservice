import json
import pika
from dependencies import get_sync_db
from services.producto_service import get_all_productos
from datetime import datetime
from models.producto import ProductoModel


def procesar_mensaje(ch, method, props, body):
    """
    Procesa mensajes de productos_queue y responde usando RPC
    """
    try:
        mensaje = json.loads(body)
        print(f"📨 Procesando mensaje: {mensaje}")

        # Obtener información de respuesta
        reply_to = props.reply_to
        correlation_id = props.correlation_id

        if not reply_to:
            print("⚠️ Mensaje sin reply_to - no se puede responder")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        # Procesar según la acción
        response = None
        db = next(get_sync_db())

        if mensaje.get("action") == "list":
            print("🔍 Listando productos...")

            # Obtener parámetros del mensaje
            skip = mensaje.get("skip", 0)
            limit = mensaje.get("limit", 100)
            activo = mensaje.get("activo", None)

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

            print(f"✅ {len(resultado)} productos encontrados")

        elif mensaje.get("action") == "get_by_id":
            print(f"🔍 Buscando producto ID: {mensaje.get('id')}")
            producto = (
                db.query(ProductoModel)
                .filter(ProductoModel.id == mensaje.get("id"))
                .first()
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

        elif mensaje.get("action") == "create":
            print("🔍 Creando producto...")
            datos = mensaje.get("data", {})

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

        elif mensaje.get("action") == "update":
            print(f"🔍 Actualizando producto ID: {mensaje.get('id')}")
            producto = (
                db.query(ProductoModel)
                .filter(ProductoModel.id == mensaje.get("id"))
                .first()
            )

            if producto:
                datos = mensaje.get("data", {})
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

        elif mensaje.get("action") == "delete":
            print(f"🔍 Eliminando producto ID: {mensaje.get('id')}")
            producto = (
                db.query(ProductoModel)
                .filter(ProductoModel.id == mensaje.get("id"))
                .first()
            )

            if producto:
                db.delete(producto)
                db.commit()
                response = {
                    "status": "success",
                    "message": "Producto eliminado correctamente",
                }
            else:
                response = {"status": "error", "message": "Producto no encontrado"}

        else:
            response = {
                "status": "error",
                "message": f"Acción desconocida: {mensaje.get('action')}",
            }

        db.close()

        # Enviar respuesta
        ch.basic_publish(
            exchange="",
            routing_key=reply_to,
            body=json.dumps(response),
            properties=pika.BasicProperties(
                correlation_id=correlation_id,
                delivery_mode=2,  # Persistente
            ),
        )

        print(f"✅ Respuesta enviada a {reply_to}")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print(f"❌ Error procesando mensaje: {e}")
        import traceback

        traceback.print_exc()

        # Enviar respuesta de error si hay reply_to
        if props.reply_to:
            error_response = {
                "status": "error",
                "message": f"Error procesando solicitud: {str(e)}",
            }

            try:
                ch.basic_publish(
                    exchange="",
                    routing_key=props.reply_to,
                    body=json.dumps(error_response),
                    properties=pika.BasicProperties(
                        correlation_id=props.correlation_id
                    ),
                )
            except:
                pass  # No se pudo enviar respuesta de error

        ch.basic_ack(delivery_tag=method.delivery_tag)
