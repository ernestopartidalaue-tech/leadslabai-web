# leadslabai-web
LeadsLab AI 2027 — Corporate website, AI Assessment, Insights &amp; Experience.

## Revisión editorial privada

Python 3.12, Django, SQLite y WhiteNoise. En Mac o Linux, desde el repositorio:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py test
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:3000
```

Abre http://127.0.0.1:3000/es-mx/ y /admin/ en el mismo equipo. En revisión se bloquea la indexación. La clave temporal cambia al reiniciar y cierra sesiones. Configura SECRET_KEY de forma privada para conservar sesiones.

## Edición

En /admin/ asigna al personal editorial permisos de ver, añadir y cambiar Insights y Experiencias. Reserva al superusuario la publicación, las imágenes de portada y la gestión de permisos. Concede acceso a Leads solo al equipo que atiende consultas. Las consultas llegan a esa bandeja, sin notificaciones. WHATSAPP admite número internacional solo con dígitos.

Guarda un borrador y después guarda en revisión. El superusuario verifica fuentes, consentimiento, derechos y fechas antes de publicar. La fecha futura retrasa la visibilidad. Conserva el slug y enlaza desde la traducción al original. Los casos requieren autorización y evidencia interna. No introduzcas datos privados en campos públicos. En Fotografías editoriales selecciona página, archivo, procedencia y ambos textos alternativos. Activa la autorización después de verificarla.

## Alcance y operación

El contenido base vive en web/content.py. Academy atiende aprendizaje, Empresas y EstrategAI decisión comercial, AI Lab y Soluciones evaluación técnica. Las páginas ofrecen respuesta directa y ejemplo. Los artículos admiten atribución, fuentes y fecha. El sitemap incluye solo contenido visible. Sin garantía de posicionamiento ni citas.

Antes del lanzamiento validar v1.3, identidad y textos legales, completar contenido autorizado, migración de URLs, analítica con consentimiento y pruebas de rendimiento. Definir ORIGIN HTTPS, SECRET_KEY y PUBLIC=1 solo en infraestructura autorizada con TLS, almacenamiento privado persistente y límites de tráfico y subida en el proxy. Usar servidor WSGI, no runserver. Revisar manage.py check --deploy. Respaldar en reposo db.sqlite3 y media/ en almacenamiento cifrado antes de cada migración y ensayar restauración junto al commit anterior. No servir media/ directamente.
