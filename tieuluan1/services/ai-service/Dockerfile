# ============================================
# SYMBOLIC AI SERVICE DOCKER
# Real service runs on host machine (localhost:8007)
# This container just forwards requests
# ============================================

FROM nginx:alpine

# Copy nginx config to forward to host
RUN echo 'server {' > /etc/nginx/conf.d/default.conf && \
    echo '    listen 8007;' >> /etc/nginx/conf.d/default.conf && \
    echo '    server_name ai-service;' >> /etc/nginx/conf.d/default.conf && \
    echo '' >> /etc/nginx/conf.d/default.conf && \
    echo '    location / {' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_pass http://host.docker.internal:8007;' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_set_header Host $host;' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_set_header X-Real-IP $remote_addr;' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_set_header X-Forwarded-Proto $scheme;' >> /etc/nginx/conf.d/default.conf && \
    echo '    }' >> /etc/nginx/conf.d/default.conf && \
    echo '' >> /etc/nginx/conf.d/default.conf && \
    echo '    # Health check endpoint' >> /etc/nginx/conf.d/default.conf && \
    echo '    location /api/ai/health {' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_pass http://host.docker.internal:8007/api/ai/health;' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_connect_timeout 5s;' >> /etc/nginx/conf.d/default.conf && \
    echo '        proxy_read_timeout 10s;' >> /etc/nginx/conf.d/default.conf && \
    echo '    }' >> /etc/nginx/conf.d/default.conf && \
    echo '}' >> /etc/nginx/conf.d/default.conf

# Add a README inside container
RUN echo '========================================' > /README.txt && \
    echo 'AI SERVICE SYMBOLIC CONTAINER' >> /README.txt && \
    echo '========================================' >> /README.txt && \
    echo '' >> /README.txt && \
    echo 'This container is a PROXY only!' >> /README.txt && \
    echo 'Real AI service runs on HOST machine.' >> /README.txt && \
    echo '' >> /README.txt && \
    echo 'Host service: http://localhost:8007' >> /README.txt && \
    echo 'Docker proxy: http://ai-service:8007' >> /README.txt && \
    echo '' >> /README.txt && \
    echo 'Why? To avoid heavy Docker build (3GB+)' >> /README.txt && \
    echo 'AI service with TF/PyTorch runs on host.' >> /README.txt && \
    echo '========================================' >> /README.txt

EXPOSE 8007

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://host.docker.internal:8007/api/ai/health || exit 1

CMD ["nginx", "-g", "daemon off;"]
