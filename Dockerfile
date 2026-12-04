FROM busybox:1.37-musl

COPY index.html /www/index.html
COPY styles/ /www/styles/
COPY src/ /www/src/
COPY assets/ /www/assets/

EXPOSE 80
CMD ["httpd", "-f", "-p", "80", "-h", "/www"]
