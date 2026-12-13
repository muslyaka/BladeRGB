PALETTE_SIZE = 16


def slider(key, label, minimum, maximum, step, default, decimals=2, suffix=""):
    return {
        "key": key,
        "label": label,
        "min": float(minimum),
        "max": float(maximum),
        "step": float(step),
        "default": float(default),
        "decimals": int(decimals),
        "suffix": suffix,
    }


EFFECT_PARAMETER_SCHEMA = {
    "Static": [],
    "Gradient": [
        slider("gradient_repeat", "Повтор градиента", 0.25, 4.0, 0.05, 1.0),
        slider("gradient_offset", "Смещение цветов", 0.0, 1.0, 0.01, 0.0),
    ],
    "Rainbow": [
        slider("rainbow_saturation", "Насыщенность", 0.15, 1.0, 0.01, 0.95),
        slider("rainbow_width", "Повторы спектра", 0.2, 2.5, 0.05, 1.0),
        slider("hue_shift", "Сдвиг оттенка", 0.0, 1.0, 0.01, 0.0),
    ],
    "Aurora": [
        slider("aurora_detail", "Детализация", 0.3, 3.0, 0.05, 1.0),
        slider("aurora_glow", "Мягкое свечение", 0.0, 1.0, 0.01, 0.68),
    ],
    "Plasma": [
        slider("plasma_detail", "Детализация", 0.35, 3.0, 0.05, 1.0),
        slider("plasma_warp", "Искажение", 0.0, 2.5, 0.05, 1.0),
    ],
    "Wave": [
        slider("wave_span", "Циклов по ширине", 0.25, 3.0, 0.05, 1.0),
        slider("wave_smooth", "Мягкость смешивания", 0, 1, 0.01, 0.85),
        slider("wave_depth", "Глубина затемнения", 0, 1, 0.01, 0.0),
        slider("wave_reverse", "Обратное направление", 0, 1, 1, 0, 0),
    ],
    "Color Sweep": [
        slider("wave_width", "Ширина фронта", 0.05, 1.5, 0.05, 0.45),
        slider("wave_softness", "Мягкость перехода", 0.0, 1.0, 0.01, 1.0),
        slider("wave_highlight", "Блик на гребне", 0.0, 1.0, 0.01, 0.0),
        slider("wave_bounce", "Обратный ход через раз", 0, 1, 1, 0, 0),
    ],
    "Sine Wave": [
        slider("wave_frequency", "Частота волн", 0.4, 6.0, 0.05, 2.0),
        slider("wave_sharpness", "Резкость фронта", 0.4, 6.0, 0.05, 1.0),
    ],
    "Radial": [
        slider("radial_density", "Плотность колец", 0.4, 5.0, 0.05, 1.6),
        slider("center_x", "Центр по горизонтали", 0.0, 1.0, 0.01, 0.5),
        slider("center_y", "Центр по вертикали", 0.0, 1.0, 0.01, 0.5),
    ],
    "Scanner": [
        slider("scanner_floor", "Яркость фона", 0, 1, 0.01, 0.12),
        slider("scanner_halo", "Ореол луча", 0, 1, 0.01, 0.16),
        slider("scanner_width", "Ширина луча", 0.01, 0.20, 0.005, 0.035, 3),
        slider("scanner_glow", "Свечение луча", 0.1, 1.0, 0.01, 1.0),
    ],
    "Twinkle": [
        slider("twinkle_density", "Плотность искр", 0.2, 3.0, 0.05, 1.0),
        slider("twinkle_sharpness", "Резкость искр", 2.0, 20.0, 0.5, 8.0, 1),
        slider("twinkle_floor", "Фоновое свечение", 0.0, 0.5, 0.01, 0.16),
    ],
    "Fire": [
        slider("fire_turbulence", "Турбулентность", 0.2, 3.0, 0.05, 1.0),
        slider("fire_height", "Высота пламени", 0.25, 1.5, 0.05, 0.9),
    ],
    "Ocean": [
        slider("ocean_chop", "Волнение", 0.2, 3.0, 0.05, 1.0),
        slider("ocean_depth", "Глубина цвета", 0.25, 1.5, 0.05, 1.0),
    ],
    "Matrix": [
        slider("matrix_trail", "Длина шлейфа", 0.08, 0.9, 0.01, 0.42),
        slider("matrix_density", "Плотность потоков", 0.35, 2.0, 0.05, 1.0),
    ],
    "Breathing": [
        slider("breathing_min", "Минимальная яркость", 0.0, 0.5, 0.01, 0.08),
        slider("breathing_curve", "Характер дыхания", 0.5, 4.0, 0.05, 1.0),
    ],
    "Color Cycle": [],
    "Neon Flow": [
        slider("flow_twist", "Изгиб потока", 0.0, 5.0, 0.05, 1.6),
        slider("flow_width", "Число лент", 0.3, 4.0, 0.05, 1.35),
    ],
    "Lava Lamp": [
        slider("lava_blob_size", "Размер пузырей", 0.06, 0.35, 0.01, 0.17),
        slider("lava_contrast", "Контраст пузырей", 0.5, 4.0, 0.05, 1.8),
    ],
    "Comet": [
        slider("comet_lane", "Положение траектории", 0, 1, 0.01, 0.5),
        slider("comet_width", "Размер ядра", 0.015, 0.18, 0.005, 0.055, 3),
        slider("comet_tail", "Длина хвоста", 0.05, 0.8, 0.01, 0.32),
    ],
    "Pulse Rings": [
        slider("ring_count", "Количество колец", 1.0, 8.0, 0.25, 3.0, 2),
        slider("ring_width", "Толщина колец", 0.015, 0.18, 0.005, 0.06, 3),
        slider("center_x", "Центр по горизонтали", 0.0, 1.0, 0.01, 0.5),
        slider("center_y", "Центр по вертикали", 0.0, 1.0, 0.01, 0.5),
    ],
    "Dual Wave": [
        slider("dual_mix", "Баланс волн", 0.0, 1.0, 0.01, 0.5),
        slider("wave_frequency", "Частота волн", 0.4, 6.0, 0.05, 2.0),
        slider("wave_sharpness", "Резкость фронта", 0.4, 6.0, 0.05, 1.0),
    ],
}

EFFECT_PARAM_DEFAULTS = {
    item["key"]: item["default"]
    for items in EFFECT_PARAMETER_SCHEMA.values()
    for item in items
}
EFFECT_PARAM_KEYS = set(EFFECT_PARAM_DEFAULTS)

# The overview and the renderer use the same parameter keys and bounds.
DESCRIPTIONS = {
    "Wave": ("Волны", "Палитра движется по клавиатуре целиком. Один цикл показывает всю гамму от края до края."),
    "Sine Wave": ("Волны", "Классическая волна. Цвета идут от первого к последнему и обратно, как в ранних версиях."),
    "Color Sweep": ("Волны", "Один цвет заполняет клавиатуру, затем его сменяет следующий. Пауза действует на всю клавиатуру."),
    "Dual Wave": ("Волны", "Две волны пересекаются под прямым углом. Баланс определяет, какая заметнее."),
    "Radial": ("Волны", "Цветные круги расходятся из выбранной точки."),
    "Pulse Rings": ("Волны", "Узкие кольца света расходятся по тёмному фону."),
    "Static": ("Цвет", "Все клавиши светятся первым цветом палитры."),
    "Gradient": ("Цвет", "Плавная растяжка палитры скользит вдоль выбранного направления."),
    "Rainbow": ("Цвет", "Полный спектр радуги. Цвета создаются автоматически, независимо от палитры."),
    "Color Cycle": ("Цвет", "Все клавиши одновременно меняют цвет по порядку палитры. Выберите хотя бы два цвета."),
    "Breathing": ("Цвет", "Клавиатура плавно гаснет и снова загорается. За один вдох меняется один цвет."),
    "Scanner": ("Свет", "Луч проходит туда и обратно. Первый цвет задаёт фон, последний — цвет луча."),
    "Comet": ("Свет", "Яркое ядро тянет за собой цветной хвост. Траектория смещается поперёк движения."),
    "Matrix": ("Свет", "Отдельные потоки света стекают по столбцам клавиш."),
    "Twinkle": ("Свет", "Клавиши вспыхивают в разном ритме. Плотность определяет, сколько искр видно вместе."),
    "Neon Flow": ("Свет", "Изогнутые световые ленты проходят через все цвета палитры."),
    "Aurora": ("Природа", "Мягкие переливы с мерцающей полосой света в центре."),
    "Fire": ("Природа", "Пламя поднимается от нижнего ряда. Расположите цвета от тёмного к светлому."),
    "Ocean": ("Природа", "Плавная рябь играет на поверхности. Последний цвет палитры отвечает за блики."),
    "Lava Lamp": ("Природа", "Цветные пятна медленно сближаются и сливаются."),
    "Plasma": ("Природа", "Волнистые поля смешивают цвета палитры в движущийся узор."),
}
TIMED = {"Wave", "Color Sweep", "Color Cycle"}
DIRECTIONAL = {"Wave","Sine Wave","Color Sweep","Dual Wave","Scanner","Comet","Neon Flow","Rainbow","Gradient"}
HINTS = {
    "gradient_offset":"Сдвигает начальную точку вдоль палитры.",
    "rainbow_width":"1 — полный спектр от края до края. 2 — два спектра.",
    "rainbow_saturation":"Уменьши, чтобы получить пастельные цвета.",
    "hue_shift":"Выбирает начальный оттенок радуги.",
    "aurora_detail":"Добавляет мелкие блики вдоль полосы сияния.",
    "aurora_glow":"Затемняет фон по краям светящейся полосы.",
    "plasma_detail":"Чем выше значение, тем мельче узор.",
    "plasma_warp":"Закручивает границы цветных пятен.",
    "wave_reverse":"Меняет направление движения на противоположное.",
    "wave_bounce":"Каждая следующая заливка начинается с другого края.",
    "wave_softness":"Смягчает границы полосы смешивания.",
    "wave_highlight":"Добавляет белый свет на границе двух цветов.",
    "radial_density":"Увеличь, чтобы круги располагались ближе друг к другу.",
    "scanner_halo":"Добавляет рассеянный свет по сторонам луча.",
    "scanner_width":"Расширяет центральную полосу луча.",
    "scanner_glow":"Определяет яркость луча относительно фона.",
    "twinkle_density":"Чем выше значение, тем больше клавиш светится одновременно.",
    "twinkle_sharpness":"Укорачивает яркую часть вспышки.",
    "twinkle_floor":"Свет между вспышками. При нуле клавиши гаснут полностью.",
    "fire_turbulence":"Усиливает колебания языков пламени.",
    "fire_height":"1 — огонь достигает верхнего ряда.",
    "ocean_chop":"Усиливает перепады между бликами и тенями.",
    "ocean_depth":"Смещает оттенки к началу палитры.",
    "matrix_trail":"Как далеко тянется свет за каждой каплей.",
    "matrix_density":"Чем выше значение, тем меньше расстояние между каплями.",
    "breathing_curve":"Увеличь, чтобы свет дольше оставался приглушённым.",
    "flow_twist":"Сильнее изгибает световые ленты.",
    "flow_width":"Чем выше значение, тем больше лент видно одновременно.",
    "lava_blob_size":"Увеличь, чтобы соседние пятна сливались чаще.",
    "lava_contrast":"Подчёркивает светлую середину каждого пятна.",
    "comet_width":"Увеличивает светящуюся часть кометы.",
    "comet_tail":"Определяет, как далеко тянется след.",
    "ring_count":"Больше колец — меньше расстояние между ними.",
    "ring_width":"Увеличивает ширину светлой части кольца.",
    "speed":"1× — обычный темп. 2× — вдвое быстрее.",
    "angle":"0° — вправо, 90° — вниз, 180° — влево, 270° — вверх.",
    "palette_transition":"Время смены одного цвета на другой.",
    "palette_delay":"0 с — непрерывное движение. На волне пауза действует для каждой клавиши отдельно.",
    "wave_span":"1 — одна полная палитра по ширине. 2 — два повтора.",
    "wave_depth":"Чем больше значение, тем темнее участок между гребнями.",
    "wave_smooth":"Смягчает начало и конец перехода между соседними цветами.",
    "wave_frequency":"Чем выше значение, тем больше полос помещается на клавиатуре.",
    "wave_sharpness":"Большие значения сужают светлые участки волны.",
    "wave_width":"Ширина полосы смешивания двух цветов.",
    "scanner_floor":"0 — тёмный фон за лучом.",
    "gradient_repeat":"Сколько раз палитра повторяется от края до края.",
    "breathing_min":"Яркость в нижней точке относительно общей яркости.",
    "center_x":"0 — слева, 1 — справа.",
    "center_y":"0 — сверху, 1 — снизу.",
    "comet_lane":"0,5 — движение через центр.",
    "dual_mix":"0 — видна только первая волна, 1 — только вторая.",
}


def controls(name):
    items = []
    if name in TIMED:
        items.extend([slider("palette_transition","Смена цвета",0.1,8,0.05,0.6,2," с"),
                      slider("palette_delay","Пауза на цвете",0,8,0.1,0,1," с")])
    elif name != "Static":
        items.append(slider("speed","Скорость",0.05,3,0.05,1,2,"×"))
    if name in DIRECTIONAL:
        items.append(slider("angle","Направление",0,360,1,0,0,"°"))
    items.extend(EFFECT_PARAMETER_SCHEMA[name])
    return [dict(item, hint=HINTS.get(item["key"],""),
                 toggle=item["key"] in ("wave_bounce","wave_reverse")) for item in items]


def defaults(name):
    return {item["key"]:item["default"] for item in controls(name)}



PALETTE_PRESETS = {
    "Northern": {
        "label": "Северное сияние",
        "colors": ["#06141f", "#0b3142", "#0f766e", "#2dd4bf", "#67e8f9", "#7c83fd", "#b794f4", "#e9d5ff"],
    },
    "Sunset": {
        "label": "Тёплый закат",
        "colors": ["#22092c", "#4a1942", "#893168", "#da4167", "#f26b38", "#f59e0b", "#ffd166", "#fff1c1"],
    },
    "Ice": {
        "label": "Лёд",
        "colors": ["#071a2b", "#0b3558", "#0e7490", "#22d3ee", "#67e8f9", "#bae6fd", "#dbeafe", "#f8fafc"],
    },
    "Ember": {
        "label": "Угли",
        "colors": ["#120606", "#350b0b", "#741414", "#b91c1c", "#ea580c", "#f59e0b", "#facc15", "#fef3c7"],
    },
    "Ocean": {
        "label": "Глубокий океан",
        "colors": ["#020617", "#082f49", "#0c4a6e", "#0369a1", "#0284c7", "#06b6d4", "#2dd4bf", "#99f6e4"],
    },
    "Sakura": {
        "label": "Сакура",
        "colors": ["#2a1428", "#52213f", "#7c2d5b", "#be4778", "#ec6f9e", "#f9a8d4", "#fbcfe8", "#fff1f6"],
    },
    "Forest": {
        "label": "Лес",
        "colors": ["#07130d", "#0b2b1b", "#14532d", "#15803d", "#22c55e", "#4ade80", "#86efac", "#d1fae5"],
    },
    "Vapor": {
        "label": "Vaporwave",
        "colors": ["#10002b", "#240046", "#5a189a", "#9d4edd", "#c77dff", "#ff4dbe", "#00d4ff", "#7df9ff"],
    },
    "Candy": {
        "label": "Конфетная",
        "colors": ["#ff5d8f", "#ff87ab", "#ffc2d1", "#ffe5ec", "#bde0fe", "#a2d2ff", "#cdb4db", "#b8c0ff"],
    },
    "Mono": {
        "label": "Монохром",
        "colors": ["#050505", "#121212", "#242424", "#3a3a3a", "#5c5c5c", "#858585", "#b8b8b8", "#f3f3f3"],
    },
}


EXTRA_PRESETS = {
    "Neon River": {
        "effect": "Neon Flow",
        "palette": PALETTE_PRESETS["Vapor"]["colors"],
        "params": {"speed": 0.72, "scale": 1.25, "brightness": 0.72, "angle": 18, "flow_twist": 1.9, "flow_width": 1.4},
    },
    "Calm Lava": {
        "effect": "Lava Lamp",
        "palette": ["#130f20", "#2c183d", "#5b235c", "#9a3469", "#d35462", "#ef7b5a", "#f4b66f", "#ffe7ad"],
        "params": {"speed": 0.38, "scale": 1.0, "brightness": 0.66, "lava_blob_size": 0.19, "lava_contrast": 1.7},
    },
    "Blue Comet": {
        "effect": "Comet",
        "palette": ["#020617", "#082f49", "#0c4a6e", "#0369a1", "#0ea5e9", "#38bdf8", "#bae6fd", "#ffffff"],
        "params": {"speed": 0.9, "scale": 1.0, "brightness": 0.78, "angle": 0, "comet_width": 0.05, "comet_tail": 0.38},
    },
    "Soft Rings": {
        "effect": "Pulse Rings",
        "palette": PALETTE_PRESETS["Northern"]["colors"],
        "params": {"speed": 0.55, "scale": 1.0, "brightness": 0.7, "ring_count": 3.4, "ring_width": 0.075},
    },
    "Crossing Waves": {
        "effect": "Dual Wave",
        "palette": PALETTE_PRESETS["Sakura"]["colors"],
        "params": {"speed": 0.62, "scale": 1.1, "brightness": 0.68, "angle": 25, "dual_mix": 0.5, "wave_frequency": 2.2, "wave_sharpness": 1.2},
    },
}
