import json
import pika
from dependencies import get_sync_db
from services.product_messages.listar_productos_service import (
    procesar_mensaje_listar_productos,
    procesar_mensaje_get_producto_by_id,
)
from services.product_messages.crear_productos_services import (
    procesar_mensaje_crear_producto,
)
from services.product_messages.editar_productos_service import (
    procesar_mensaje_editar_producto,
)
from services.product_messages.eliminar_productos_service import (
    procesar_mensaje_eliminar_producto,
)


def procesar_mensaje(ch, method, props, body):
    """
    Procesa mensajes de productos_queue y responde usando RPC
    """
    try:
        mensaje = json.loads(body)
        print("📨 Procesando mensaje: ")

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

            response = procesar_mensaje_listar_productos(db, skip, limit, activo)

        elif mensaje.get("action") == "get_by_id":
            id = mensaje.get("id")
            print(f"🔍 Buscando producto ID: {id}")

            response = procesar_mensaje_get_producto_by_id(db, id)

        elif mensaje.get("action") == "create":
            print("🔍 Creando producto...")
            datos = mensaje.get("data", {})

            response = procesar_mensaje_crear_producto(db, datos)

        elif mensaje.get("action") == "update":
            id = mensaje.get("id")
            print(f"🔍 Actualizando producto ID: {id}")

            datos = mensaje.get("data", {})
            response = procesar_mensaje_editar_producto(db, id, datos)

        elif mensaje.get("action") == "delete":
            id = mensaje.get("id")
            print(f"🔍 Eliminando producto ID: {id}")

            response = procesar_mensaje_eliminar_producto(db, id)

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

        print("✅ Respuesta enviada")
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
