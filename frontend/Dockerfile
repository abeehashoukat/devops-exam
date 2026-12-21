FROM nginx:1.27-alpine

# Replace the default site config with ours (serves files + proxies /api).
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy the static website.
COPY index.html style.css app.js /usr/share/nginx/html/

EXPOSE 80
