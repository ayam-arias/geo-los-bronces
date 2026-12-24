# Cómo se calcularon glaciares, relaves y nieve
1. Glaciares: `IPG_2022_v2.shp` (DGA) en UTM 19S. Distancia mínima desde el borde de cada glaciar hasta 216 instalaciones de Los Bronces y Andina (Sernageomin, 2025) y los relaves altos de ambas faenas. Se guardan los que están a 10 km o menos, o dentro de la cuenca del Mapocho en Los Almendros.
2. Relaves: capa `CD_R2026` del catastro de Sernageomin, región 13. La distancia es al recorrido del agua de la mina al mar.
3. Nieve: Sentinel-2 L2A del 8 y 28-nov-2026, a 20 m. NDSI = (B3 - B11) / (B3 + B11) mayor que 0,4, y banda roja mayor que 0,10. Se excluyen nubes y sombras con la banda SCL. Superficie dentro de la cuenca del río San Francisco antes de Yerba Loca (136,8 km2; 98,9 % válida).
4. Lluvia y nieve: Open-Meteo Historical API en 33,146 S, 70,295 O. Contraste: NASA POWER.
