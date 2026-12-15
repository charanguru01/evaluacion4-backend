# Evaluación N° 4 - Programación Back End (API REST)

API RESTful desarrollada con **Django REST Framework**, autenticación con **Simple JWT**, permisos granulares a nivel de objeto con **Django Guardian**, integración de pagos con **Webpay Plus (Transbank)** y despliegue productivo en **Render**.

## Endpoints Principales

| Método | Endpoint | Autenticación | Descripción |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/registro/` | Pública (`AllowAny`) | Registra un nuevo usuario (`username`, `email`, `password`). |
| `POST` | `/api/token/` | Pública (`AllowAny`) | Genera los tokens JWT (`access` y `refresh`). |
| `POST` | `/api/token/refresh/` | Pública (`AllowAny`) | Renueva el token `access` usando el token `refresh`. |
| `GET` | `/api/productos/` | Bearer Token (JWT) | Lista todos los productos disponibles. |
| `POST` | `/api/productos/` | Bearer Token (JWT) | Crea un producto y asigna permisos de edición/borrado al creador vía **Django Guardian**. |
| `GET` | `/api/productos/{id}/` | Bearer Token (JWT) | Obtiene el detalle de un producto específico. |
| `PUT` / `PATCH` | `/api/productos/{id}/` | Bearer Token + Guardian | Modifica un producto (solo permitido para el dueño del objeto). |
| `DELETE` | `/api/productos/{id}/` | Bearer Token + Guardian | Elimina un producto (solo permitido para el dueño del objeto). |
| `POST` | `/api/productos/{id}/pagar/` | Bearer Token (JWT) | Inicia una transacción de pago en **Webpay Plus (Transbank)** y retorna `token_ws` y `url_webpay`. |
| `POST` | `/api/productos/confirmar-pago/` | Pública (`AllowAny`) | Confirma una transacción en **Webpay Plus** enviando `token_ws`. |