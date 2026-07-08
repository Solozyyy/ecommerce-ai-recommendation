This `ui` folder contains a portable copy of the Gateway app's templates and static assets extracted from the `kiemtra1/gateway/gateway_app` Django app.

Structure:
- gateway_app/
  - templates/gateway_app/        # Django templates (base and pages)
  - static/gateway_app/           # CSS, JS, widget assets
- docs/ai/design/                 # UI reference images and notes

Origin mapping (source -> this copy):
- kiemtra1/gateway/gateway_app/templates/gateway_app/customer_base.html -> gateway_app/templates/gateway_app/customer_base.html
- kiemtra1/gateway/gateway_app/templates/gateway_app/customer.html -> gateway_app/templates/gateway_app/customer.html
- kiemtra1/gateway/gateway_app/templates/gateway_app/staff_base.html -> gateway_app/templates/gateway_app/staff_base.html
- kiemtra1/gateway/gateway_app/templates/gateway_app/staff.html -> gateway_app/templates/gateway_app/staff.html
- kiemtra1/gateway/gateway_app/static/gateway_app/customer.css -> gateway_app/static/gateway_app/customer.css
- kiemtra1/gateway/gateway_app/static/gateway_app/staff.css -> gateway_app/static/gateway_app/staff.css
- kiemtra1/gateway/gateway_app/static/gateway_app/style.css -> gateway_app/static/gateway_app/style.css
- kiemtra1/gateway/gateway_app/static/gateway_app/chatwidget.css -> gateway_app/static/gateway_app/chatwidget.css
- kiemtra1/gateway/gateway_app/static/gateway_app/customer.js -> gateway_app/static/gateway_app/customer.js
- kiemtra1/gateway/gateway_app/static/gateway_app/chatwidget.js -> gateway_app/static/gateway_app/chatwidget.js

Notes:
- Templates reference static paths like `/static/gateway_app/...`. When importing into another Django project, ensure the `staticfiles` configuration and app namespace match or update template paths accordingly.
- Images/fonts referenced by CSS may not be included; verify `static/gateway_app/images` and copy any needed assets.

If you want, I can now:
- scan for images referenced by templates/CSS and copy them into `ui/gateway_app/static/gateway_app/images`.
- update `manage_todo_list` and mark the export steps completed.
