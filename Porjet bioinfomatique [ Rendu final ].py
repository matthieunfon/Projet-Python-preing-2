"""Analysis of live bacteria counts in mice treated with antibiotics"""

import os

import pandas as pd
import random
import matplotlib.pyplot as plt
# ---------------------------------------------------------
# Settings ( change them if your CSV uses other names)
# --------------------------------------------------------

INPUT_FILE = 'data_of_file.csv'
print(os.path.exists(INPUT_FILE))
OUTPUT_DIR = 'output'
os.makedirs(OUTPUT_DIR, exist_ok=True)
IMAGES_DIR = 'images'
os.makedirs(IMAGES_DIR, exist_ok=True)

COL_MOUSE = 'mouse_ID'
COL_TREATMENT = 'treatment'
COL_DAY = 'mouse_age_days'
COL_COUNT = 'counts_live_bacteria_per_wet_g'
COL_CDF = "cdf"
COL_SITE = 'sample_site'
name = 'results'
SACRIFICE_DAY = None

SITE_FECES = 'Colon'
SITE_CAECUM = 'Caecum'
SITE_ILEUM = 'Ileum'


# Aesthetic : one cuve per treatment (same colors on all figures)
COLOR_ANTIBIOTIC = 'red'
COLOR_PLACEBO = 'steelblue'
Y_LABEL = 'log10 (live bacteria / wet g)'
MAX_DAY = 21


def get_color(treatment):
    """ Return the color of a treatment """
    if treatment == 'Antibiotic':
        return COLOR_ANTIBIOTIC
    else:
        return COLOR_PLACEBO


    
def plot_feces(df):
    """ Figure 1 : one curve per mouse (min/max area mean per treatment)"""
    # Keep only faecal rows and the 4 useful columns
    data = df[df[COL_SITE] == SITE_FECES]
    data = data[[COL_MOUSE, COL_TREATMENT, COL_DAY, COL_COUNT]]
    data.to_csv(os.path.join(OUTPUT_DIR, 'feces.csv'), index=False)
    plt.figure(figsize=(9, 6))

    for treatment in data[COL_TREATMENT].unique():
        color = get_color(treatment)
        group = data[data[COL_TREATMENT] == treatment]
        # One curve for each mouse
        for mouse in group[COL_MOUSE].unique():
            one_mouse = group[group[COL_MOUSE] == mouse]
            one_mouse = one_mouse.sort_values(COL_DAY)
            plt.plot(one_mouse[COL_DAY], one_mouse[COL_COUNT],color=color, alpha=0.35)

        # Min, max and mean of the group for each day
        by_day = group.groupby(COL_DAY)[COL_COUNT]
        minimum = by_day.min()
        maximum = by_day.max()
        mean = by_day.mean()

        plt.fill_between(minimum.index, minimum, maximum,
                         color=color, alpha=0.15)
        plt.plot(mean.index, mean, color=color,
                 linewidth=3, label=treatment + '(mean)')

    # Aesthetic Figure 1
    plt.title('Fecal live bacteria')
    plt.xlabel('Experimental day', fontsize=13,
               color='steelblue', fontweight='bold')
    plt.ylabel(Y_LABEL, fontsize=13, color='steelblue', fontweight='bold')
    plt.legend()
    plt.savefig(os.path.join(IMAGES_DIR, 'feces.png'), dpi=200)
    plt.show()

  # --------------------------------------------------------------------------
  # Figure 2 & 3 : caecum and ileum
  # ------------------------------------------------------------------------


def plot_boxplot(df, site, title, name):
    """Filter one organ at sacrifice day, save the CSV and draw a boxplot."""
    data = df[df[COL_SITE] == site]
    day = SACRIFICE_DAY if SACRIFICE_DAY is not None else data[COL_DAY].max()
    data = data[data[COL_DAY] == day]
    data = data[[COL_TREATMENT, COL_COUNT]]

    data.to_csv(os.path.join(OUTPUT_DIR, f'{name}.csv'), index=False)

    treatments = sorted(data[COL_TREATMENT].unique())
    values = [data[data[COL_TREATMENT] == t][COL_COUNT] for t in treatments]

    plt.figure(figsize=(7, 6))
    plt.boxplot(values, tick_labels=treatments, showfliers=False)

    # individual points with a small horizontal jitter
    for i,  (treatment, vals) in enumerate(zip(treatments, values), start=1):
        jitter = [i + random.uniform(-0.1, 0.1) for _ in vals]
        plt.plot(jitter, vals, linestyle='None', marker='o',color=get_color(treatment), alpha=0.8)

    plt.title(title)
    plt.xlabel('Treatment', fontsize=13, color='steelblue', fontweight='bold')
    plt.ylabel(Y_LABEL)
    plt.savefig(os.path.join(IMAGES_DIR, f'{name}.png'), dpi=200)
    plt.show()

# ---------------------------------------------------------
# Main program
# ---------------------------------------------------------
df = pd.read_csv(INPUT_FILE, sep=';')
print(df[COL_TREATMENT].unique())
print(df.columns)
df = df[df[COL_DAY] <= MAX_DAY]   # keep only days 0 to 21
print(df[COL_SITE].unique())      # to check the site names
print(df.head())

plot_feces(df)
plot_boxplot(df, SITE_CAECUM, 'Caecum live bacteria', 'caecum')
plot_boxplot(df, SITE_ILEUM, 'Ileum live bacteria', 'ileum')