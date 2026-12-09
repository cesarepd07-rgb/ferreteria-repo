import reflex as rx

config = rx.Config(
    app_name="ferreteria_web",
    plugins=[rx.plugins.RadixThemesPlugin(), rx.plugins.SitemapPlugin()],
)
