from fastapi import FastAPI
import threading
import time
from services.consumer_services import consumir_mensajes
from contextlib import asynccontextmanager


app = FastAPI(title="Productos Microservice", version="1.0.0")


def iniciar_consumidor():
    """Función para iniciar el consumidor con mejor manejo de errores"""
    print("🚀 Iniciando hilo del consumidor...")
    time.sleep(2)  # Pequeña pausa para asegurar que FastAPI esté listo

    try:
        consumir_mensajes()
    except Exception as e:
        print(f"❌ Error fatal en el consumidor: {e}")
        import traceback

        traceback.print_exc()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- STARTUP ---
    print("⚡ STARTUP: Iniciando consumidor...")
    consumidor_thread = threading.Thread(
        target=iniciar_consumidor, name="RabbitMQ-Consumer", daemon=True
    )
    consumidor_thread.start()
    print(f"🧵 Hilo del consumidor iniciado: {consumidor_thread.name}")

    yield  # La app corre aquí

    # --- SHUTDOWN (opcional) ---
    print("🛑 SHUTDOWN: Cerrando consumidor...")


app = FastAPI(title="Productos Microservice", version="1.0.0", lifespan=lifespan)


@app.get("/health")
async def health_check():
    """
    Endpoint para verificar que la app está viva
    """
    return {"status": "healthy", "service": "productos-microservice"}


@app.get("/check-consumer")
async def check_consumer():
    """Endpoint para verificar si el consumidor está activo"""
    threads = [t for t in threading.enumerate() if "RabbitMQ-Consumer" in t.name]
    return {
        "consumer_threads": len(threads),
        "active": len(threads) > 0,
        "all_threads": [t.name for t in threading.enumerate()],
    }


if __name__ == "__main__":
    import uvicorn

    print("🌐 Iniciando servidor FastAPI...")
    uvicorn.run(app, host="0.0.0.0", port=8001)
