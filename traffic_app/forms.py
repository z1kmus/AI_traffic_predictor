from django import forms

WEATHER_CHOICES = [
    ('Clear',  'Clear ☀️'),
    ('Cloudy', 'Cloudy ⛅'),
    ('Rainy',  'Rainy 🌧️'),
    ('Foggy',  'Foggy 🌫️'),
    ('Snowy',  'Snowy ❄️'),
]
DAY_CHOICES = [(i, n) for i, n in enumerate(
    ['Dushanba','Seshanba','Chorshanba','Payshanba','Juma','Shanba','Yakshanba'])]
MONTH_CHOICES = [(i, m) for i, m in enumerate(
    ['Yanvar','Fevral','Mart','Aprel','May','Iyun',
     'Iyul','Avgust','Sentabr','Oktabr','Noyabr','Dekabr'], start=1)]

TIME_INTERVAL_CHOICES = []
for slot in range(48):
    h = slot // 2; m = '00' if slot % 2 == 0 else '30'
    h2 = (slot + 1) // 2; m2 = '00' if (slot+1) % 2 == 0 else '30'
    if h2 == 24: h2 = 0
    emoji = ('🌙' if h < 5 else '🌅' if h < 7 else '🚦' if h < 10
             else '🍽️' if h < 14 else '🌤️' if h < 16 else '🚦' if h < 19
             else '🌆' if h < 21 else '🌃')
    TIME_INTERVAL_CHOICES.append(
        (str(slot), f"{emoji} {h:02d}:{m} – {h2:02d}:{m2}")
    )

ZONE_CHOICES = [
    ('1',  'Chilonzor'),
    ('2',  'Yunusobod'),
    ('3',  'Mirzo Ulugbek (Magistral)'),
    ('4',  'Shayxontohur'),
    ('5',  'Olmazor'),
    ('6',  'Sergeli'),
    ('7',  'Bektemir'),
    ('8',  'Yashnobod'),
    ('9',  'Yakkasaroy'),
    ('10', 'Markaz (Magistral)'),
    ('0',  '🗺️ Barcha 10 zona (Xarita)'),
]

def interval_to_hour(idx: int) -> int:
    return idx // 2


class PredictionForm(forms.Form):
    time_interval = forms.ChoiceField(
        choices=TIME_INTERVAL_CHOICES,
        widget=forms.Select(attrs={'class': 'form-input'}),
        label='Vaqt oralig\'i',
        initial='14',
    )
    day_of_month = forms.IntegerField(
        min_value=1, max_value=31,
        widget=forms.NumberInput(attrs={'class': 'form-input', 'placeholder': '1–31'}),
        label='Oyning kuni',
        initial=15,
    )
    day_of_week = forms.ChoiceField(
        choices=DAY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-input'}),
        label='Hafta kuni',
    )
    month = forms.ChoiceField(
        choices=MONTH_CHOICES,
        widget=forms.Select(attrs={'class': 'form-input'}),
        label='Oy',
    )
    weather = forms.ChoiceField(
        choices=WEATHER_CHOICES,
        widget=forms.Select(attrs={'class': 'form-input'}),
        label='Ob-havo',
    )
    zone = forms.ChoiceField(
        choices=ZONE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-input'}),
        label='Zona / Tuman',
        initial='0',
    )
    is_holiday = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        label='Bayram kuni?',
    )
    is_weekend = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        label='Dam olish kuni?',
    )
    incident = forms.BooleanField(
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        label='Yo\'l hodisasi bor?',
    )
