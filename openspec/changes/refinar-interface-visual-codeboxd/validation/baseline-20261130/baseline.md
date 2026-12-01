# Baseline visual

- Data/services: memory state; Xano redirected to local closed port; Cloudinary disabled; no credentials read.
- Browser: Microsoft Edge via Playwright headless.
- External image/API response behavior: unmodified.

## Captures

- `http://127.0.0.1:3036/login` at 1440x900: HTTP 200; title `CodeboxdMain | Login`; document width 1440px; 1 image elements; `login-1440.png`.
- `http://127.0.0.1:3036/` at 1440x900: HTTP 200; title `CodeboxdMain | Index`; document width 1440px; 102 image elements; `home-1440.png`.
- `http://127.0.0.1:3036/admin/demo` at 1440x900: HTTP 200; title `Amostra fictícia | Administração | Codeboxd`; document width 1440px; 1 image elements; `admin-demo-1440.png`.
- `http://127.0.0.1:3036/login` at 390x844: HTTP 200; title `CodeboxdMain | Login`; document width 390px; 1 image elements; `login-390.png`.
- `http://127.0.0.1:3036/` at 390x844: HTTP 200; title `CodeboxdMain | Index`; document width 390px; 207 image elements; `home-390.png`.
- `http://127.0.0.1:3036/admin/demo` at 390x844: HTTP 200; title `Amostra fictícia | Administração | Codeboxd`; document width 400px; 1 image elements; `admin-demo-390.png`.

## Browser errors

- None.

## Cabe?alho carregado

`Codeboxd_main/pages/login.py` declara `/codeboxd.css` antes de `/catalog-rail-drag.js`; os links Inter e `CUSTOM_CSS` aparecem depois. No DOM de `/login`, ambos os recursos estavam presentes e o CSS global do Reflex foi anexado posteriormente.
