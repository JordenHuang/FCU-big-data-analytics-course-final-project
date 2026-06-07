import pandas as pd
import numpy as np
import pyecharts
from country_name import Country_map

def minguo_to_xiyuan(date_str: str):
    date_str = date_str.replace('年', ' ').replace('月', ' ')
    date_str = date_str.split()
    return f"{int(date_str[0]) + 1911}/{date_str[1]}"

# Read data
country_df: pd.DataFrame = (
    pd.read_excel(
        "原油進口來源國.xlsx",
        skiprows=4,
    )
)
price_df: pd.DataFrame = pd.read_csv("2000_01-2026_03進口原油CIF均價.csv")

# New column 'datetime'
country_df["datetime"] = country_df["日期"].apply(minguo_to_xiyuan)
country_df["datetime"] = pd.to_datetime(country_df["datetime"], format="%Y/%m").dt.to_period("M")

price_df["datetime"] = pd.to_datetime(price_df["日期"], format="%b-%y").dt.to_period("M")

# Plots
# === 原油進口來源國與進口量(千桶) ===
amount_html = pyecharts.charts.Line(init_opts=pyecharts.options.InitOpts(width="1080px", height="820px"))

x_data = [str(p) for p in country_df["datetime"].to_list()]
amount_html = amount_html.add_xaxis(xaxis_data=x_data)

for country in list(country_df.columns[2:-1]):
    amount_html = amount_html.add_yaxis(
        series_name=country,
        stack="stack1",
        y_axis=[round(x) for x in country_df[country].to_list()],
        emphasis_opts=pyecharts.options.EmphasisOpts(
            focus="series",
            # areastyle_opts=pyecharts.options.AreaStyleOpts(opacity=0.7),
            label_opts=pyecharts.options.LabelOpts(is_show=True),
        ),
        areastyle_opts=pyecharts.options.AreaStyleOpts(opacity=0.6),
        label_opts=pyecharts.options.LabelOpts(is_show=False),
    )

amount_html = amount_html.add_yaxis(
    series_name="Total",
    y_axis=[round(x) for x in country_df["合計"].to_list()],
    # emphasis_opts=pyecharts.options.EmphasisOpts(
    #     focus="series",
    #     areastyle_opts=pyecharts.options.AreaStyleOpts(opacity=0.7),
    # ),
    label_opts=pyecharts.options.LabelOpts(is_show=True),
)

amount_html = (
    amount_html
    .set_global_opts(
        title_opts=pyecharts.options.TitleOpts(
            title="原油進口來源國與進口量(千桶)",
            pos_left="left",
        ),
        tooltip_opts=pyecharts.options.TooltipOpts(
            trigger="axis",
            axis_pointer_type="cross",
        ),
        yaxis_opts=pyecharts.options.AxisOpts(
            type_="value",
            axistick_opts=pyecharts.options.AxisTickOpts(is_show=True),
            splitline_opts=pyecharts.options.SplitLineOpts(is_show=True),
        ),
        xaxis_opts=pyecharts.options.AxisOpts(
            type_="category", boundary_gap=False, axislabel_opts=pyecharts.options.LabelOpts(is_show=True)
        ),
        legend_opts=pyecharts.options.LegendOpts(
            type_="scroll",
            orient="vertical",
            pos_top="top",
            pos_left="right",
            legend_icon="roundRect",
        ),
        datazoom_opts=[
            pyecharts.options.DataZoomOpts(
                type_="slider",
                range_start=0,
                range_end=10,
                min_value_span=11,
                pos_top="bottom",
            ),
            pyecharts.options.DataZoomOpts(type_="inside"),
        ],
    )
    .render("oil-amount.html")
)

print(f"Generate {amount_html}")


# === Price ===
price_html = pyecharts.charts.Bar(init_opts=pyecharts.options.InitOpts(width="1080px", height="820px"))

price_html = (
    price_html
    .add_xaxis([str(p) for p in price_df["datetime"][:-3].to_list()])
    .add_yaxis(
        series_name="進口數量", # TODO: Proper name
        y_axis=[round(x) for x in price_df["進口數量"][:-3].to_list()],
        label_opts=pyecharts.options.LabelOpts(is_show=True),
    )
    .extend_axis(
        yaxis=pyecharts.options.AxisOpts(
            axislabel_opts=pyecharts.options.LabelOpts(formatter="{value} (千美元)"),
            interval=250000,
        )
    )
    .set_series_opts(
        label_opts=pyecharts.options.LabelOpts(is_show=True, position="top"),
    )
    .set_global_opts(
        title_opts=pyecharts.options.TitleOpts(
            title="進口數量與總CIF價格", # TODO: Proper title
            pos_left="5%",
        ),
        xaxis_opts=pyecharts.options.AxisOpts(
            name="Time",
            axislabel_opts=pyecharts.options.LabelOpts(rotate=15)
        ),
        yaxis_opts=pyecharts.options.AxisOpts(
            name="Amount",
        ),
        legend_opts=pyecharts.options.LegendOpts(
            pos_top="top",
            legend_icon="roundRect",
        ),
        datazoom_opts=[
            pyecharts.options.DataZoomOpts(
                type_="slider",
                range_start=0,
                range_end=20,
                min_value_span=11,
                pos_bottom=0,
            ),
            pyecharts.options.DataZoomOpts(type_="inside"),
        ],
    )
)

price_line = (
    pyecharts.charts.Line(init_opts=pyecharts.options.InitOpts(width="1080px", height="820px"))
    .add_xaxis([str(p) for p in price_df["datetime"][:-3].to_list()])
    .add_yaxis("CIF總價", [round(x) for x in price_df["CIF總價"][:-3].to_list()], yaxis_index=1, z_level=10)
)

price_html = price_html.overlap(price_line)
price_html = price_html.render("price.html")

print(f"Generate {price_html}")


# === World Map and 各國進口數量 ===
country_en = []
# Ignore '其他'
for c in country_df.columns[2:-2].to_list():
    key = list(Country_map.keys())[list(Country_map.values()).index(c)]
    country_en.append(key)

tl = pyecharts.charts.Timeline()

for month_row in range(len(x_data)):
    data = [list(z) for z in zip(country_en, country_df.iloc[month_row][2:-2].to_list())]

    m = (
        pyecharts.charts.Map(init_opts=pyecharts.options.InitOpts(width="1080px", height="820px"))
        .add(
            "各國進口數量",
            data,
            maptype="world",
        )
        .set_series_opts(label_opts=pyecharts.options.LabelOpts(is_show=False))
        .set_global_opts(
            visualmap_opts=pyecharts.options.VisualMapOpts(
                max_=10000
            )
        )
    )
    tl.add(m, x_data[month_row])

tl.render("map_world.html")

print(f"Generate {tl}")
print(f"Live server: http://127.0.0.1:5500")
