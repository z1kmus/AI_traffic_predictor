"""
Folium xarita generatori — trafik darajalarini xaritada ko'rsatadi.
"""
import folium
from folium.plugins import HeatMap, MarkerCluster
import json

LEVEL_ICON = {
    'Juda past':   ('lightblue', 'info-sign'),
    'Past':        ('green',     'ok-sign'),
    "O'rtacha":    ('orange',    'warning-sign'),
    'Yuqori':      ('red',       'exclamation-sign'),
    'Juda yuqori': ('darkred',   'fire'),
    'Kritik':      ('black',     'remove-sign'),
}

def generate_traffic_map(zone_predictions: list) -> str:
    """
    zone_predictions: predict_all_zones() dan kelgan list
    Returns: HTML string (folium xarita)
    """
    # Toshkent markazi
    fmap = folium.Map(
        location=[41.2995, 69.2401],
        zoom_start=12,
        tiles=None,
    )

    # Dark tile layer
    folium.TileLayer(
        tiles='https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png',
        attr='CartoDB Dark',
        name='Dark Mode',
        max_zoom=19,
    ).add_to(fmap)

    # HeatMap uchun data
    heat_data = [
        [z['lat'], z['lon'], z['volume'] / 3000]
        for z in zone_predictions
    ]
    HeatMap(
        heat_data,
        radius=45,
        blur=30,
        min_opacity=0.3,
        gradient={0.2: '#22d3ee', 0.4: '#34d399', 0.6: '#fbbf24',
                  0.75: '#f97316', 0.9: '#ef4444', 1.0: '#dc2626'},
    ).add_to(fmap)

    # Har zona uchun marker
    for z in zone_predictions:
        icon_color, icon_name = LEVEL_ICON.get(z['level'], ('blue', 'info-sign'))

        popup_html = f"""
        <div style="font-family:monospace;min-width:180px;background:#1e293b;color:#e2e8f0;
                    padding:12px;border-radius:8px;border:1px solid #334155;">
          <b style="color:#38bdf8;font-size:14px">{z['zone_name']}</b><br>
          <hr style="border-color:#334155;margin:6px 0">
          <span style="color:#94a3b8">Hajm:</span>
          <b style="color:{z['color']}">{z['volume']:,} avto/soat</b><br>
          <span style="color:#94a3b8">Daraja:</span>
          <b style="color:{z['color']}">{z['level']}</b><br>
          <span style="color:#94a3b8">Yo'l turi:</span> {z['road_type']}
        </div>
        """
        folium.Marker(
            location=[z['lat'], z['lon']],
            popup=folium.Popup(popup_html, max_width=220),
            tooltip=f"{z['zone_name']}: {z['volume']:,} | {z['level']}",
            icon=folium.Icon(color=icon_color, icon=icon_name, prefix='glyphicon'),
        ).add_to(fmap)

        # Doira — trafik hajmiga qarab radius
        folium.CircleMarker(
            location=[z['lat'], z['lon']],
            radius=max(8, min(30, z['volume'] // 80)),
            color=z['color'],
            fill=True,
            fill_color=z['color'],
            fill_opacity=0.25,
            weight=2,
        ).add_to(fmap)

    folium.LayerControl().add_to(fmap)

    return fmap._repr_html_()
