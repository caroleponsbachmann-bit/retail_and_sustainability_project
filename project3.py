# Importation du module
from streamlit_option_menu import option_menu # type: ignore
from streamlit_authenticator import Authenticate # type: ignore

import streamlit as st # type: ignore
import pandas as pd # type: ignore
import base64 # type: ignore
import streamlit as st   # type: ignore
import base64  # type: ignore
import matplotlib.pyplot as plt  # type: ignore
# Importation du module
from streamlit_option_menu import option_menu # type: ignore
from streamlit_authenticator import Authenticate # type: ignore




# Pleine largeur (occupe plus la page)
st.set_page_config(layout="wide")

# STYLE DE LA SIDEBAR
st.markdown(
    """
    <style>
    section[data-testid="stSidebar"] {
        background-color: #439f39;
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# FONCTIONS DE STYLE
def add_bg_from_local(image_file):
    with open(image_file, "rb") as image:
        encoded = base64.b64encode(image.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: none;
        }}

        .stApp::before {{
            content: "";
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                linear-gradient(rgba(0,0,0,0.3), rgba(0,0,0,0.3)),
                url("data:image/jpg;base64,{encoded}") no-repeat center center;
            background-size: cover;
            filter: blur(4px);
            z-index: -1;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

def fond_vert():
    st.markdown(
        """
        <style>
        .stApp {
            background-image: none !important;
            background-color: #1d5f2a !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# MENU SIDEBAR
with st.sidebar:
    add_radio = st.radio(
        "Dataecosystem",
        ("Presentation", "Base des donnees", "kpIs volume vente France", "kpIs volume collecte France")
    )

# PAGES
def accueil():
    st.title("Retail & Sustainability")
    st.markdown(
        """
        <style>
        .stMarkdown, p {
            color: #000000 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.subheader("Notre équipe")
    st.write("Nous sommes une équipe engagée qui analyse la rentabilité et l’impact carbone du recyclage textile.")

    equipe = [
        {
            "nom": "Monica Jimenez",
            "linkedin": "https://www.linkedin.com/in/monica-jimenez-penagos/",
            "photo": "image_mj.png",
        },
        {
            "nom": "Carole Pons Bachmann",
            "linkedin": "https://www.linkedin.com/in/carole-pons-bachmann/",
            "photo": "photos/nom2.jpg",
        },
        {
            "nom": "Lucas Masini",
            "linkedin": "https://www.linkedin.com/in/lucas-masini-886018327/",
            "photo": "photos/nom3.jpg",
        },
        {
            "nom": "Maureen Moncheaux",
            "linkedin": "https://www.linkedin.com/in/lucas-masini-886018327/",
            "photo": "photos/nom4.jpg",
        }
    ]

    col_center = st.columns([1, 2, 1])[1]  # colonne centrale plus étroite

    for p in equipe:
        with col_center:
            with st.expander(p["nom"]):
                st.link_button("Voir LinkedIn", p["linkedin"])
                st.image(p["photo"], width=220)

def base_des_donnees():
    st.title("Dataset")
    st.markdown(
        """
        <div style="
            background-color: rgba(255, 255, 255, 0.6);
            backdrop-filter: blur(10px);
            padding: 25px;
            border-radius: 15px;
            font-size:18px;
            width: 100%;
        ">
        Nous avons utilisé la base de données **H&M Personalized Fashion Recommendations** disponible sur Kaggle, 
composée de plusieurs fichiers CSV (articles, transactions, customers, etc.) que nous avons nettoyés 
et restructurés pour les besoins de l’analyse.

Afin d’enrichir notre étude, nous avons complété ces données avec des sources externes :

• Données de poids textile issues de rapports Refashion et Fashion for Good.  
• Données d’impact carbone (CO₂) provenant de rapports spécialisés et d’outils d’estimation carbone.  
• Informations sur les magasins H&M en France extraites de bases publiques (SIRENE, data.gouv).  

L’ensemble de ces sources a été consolidé afin de construire un modèle cohérent d’analyse 
de la rentabilité et de l’impact environnemental du recyclage textile.
        </div>
        """,
        unsafe_allow_html=True
    )

# Chargement du dataset parquet (même dossier que ce script)
df = pd.read_parquet("articles_transactions.parquet")

def kpIs_volume_Vente_France():
    st.title("KPIs - Volume Vente France 2019")
    
    st.markdown(
    """
    <style>
    [data-testid="stMetricLabel"] {
        color: white !important;
    }
    [data-testid="stMetricValue"] {
        color: white !important;
    }
    h3 {
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

    df["poids_kg"] = df["quantity"] * df["Average_weight_kg"]
    df["poids_tonnes"] = df["poids_kg"] / 1000

    volume_total = df["poids_tonnes"].sum()
    st.metric("Volume total vendu 2019 (tonnes)", f"{volume_total:,.2f} t")

    # 1) Nombre de tickets = nombre de (customer_id, date) uniques par canal
    tickets_par_canal = (
    df.drop_duplicates(subset=["canal", "customer_id", "date"])
      .groupby("canal", as_index=False)
      .agg(transactions=("customer_id", "count"))
    )

    # 2) Tonnes + CA par canal
    structure_2019 = (
    df.groupby("canal", as_index=False)
      .agg(
          tonnes=("poids_tonnes", "sum"),
          chiffre_affaire=("revenue", "sum")
      )
    )

    # 3) Fusion avec tickets
    structure_2019 = structure_2019.merge(tickets_par_canal, on="canal", how="left")

    # 4) Part du CA
    total_ca = structure_2019["chiffre_affaire"].sum()
    structure_2019["part_CA_%"] = 100 * structure_2019["chiffre_affaire"] / total_ca

    # Calcul part CA
    total_ca = structure_2019["chiffre_affaire"].sum()
    structure_2019["part_CA_%"] = 100 * structure_2019["chiffre_affaire"] / total_ca

    structure_2019 = structure_2019.sort_values("chiffre_affaire", ascending=False).reset_index(drop=True)

    st.subheader("Structure 2019 par canal")

# Selectbox aligné à gauche (simple)
    canal_choisi = st.selectbox(
        "Canal",
        ["Tous"] + structure_2019["canal"].tolist()
    )

    # Construire la ligne à afficher
    if canal_choisi == "Tous":
        row = {
        "tonnes": structure_2019["tonnes"].sum(),
        "chiffre_affaire": structure_2019["chiffre_affaire"].sum(),
        "transactions": structure_2019["transactions"].sum(),
        "part_CA_%": 100.0,
    }
    else:
        row = structure_2019.loc[structure_2019["canal"] == canal_choisi].iloc[0]

    # Affichage KPI (même code dans tous les cas)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tonnes", f"{row['tonnes']:,.0f}")
    c2.metric("Chiffre d'affaire", f"{row['chiffre_affaire']:,.0f} €")
    c3.metric("Transactions", f"{int(row['transactions']):,}".replace(",", " "))
    c4.metric("Part CA", f"{row['part_CA_%']:.1f} %")
    
    st.markdown("---")
    
    fig, ax1 = plt.subplots(figsize=(6, 3))

    # Couleurs personnalisées
    couleurs = []
    for canal in structure_2019["canal"]:
        if canal.lower() == "magasin":
            couleurs.append("#093124")
        elif canal.lower() == "internet":
            couleurs.append("#802400")
        else:
            couleurs.append("#888888")

    # Barres = Tonnes
    ax1.bar(structure_2019["canal"], structure_2019["tonnes"], color=couleurs)
    ax1.set_ylabel("Tonnes vendues")
    ax1.set_xlabel("Canal")
    ax1.tick_params(axis="x", rotation=25)
    ax1.grid(axis="y", alpha=0.2)

    # Ligne = Part CA %
    ax2 = ax1.twinx()
    ax2.plot(
    structure_2019["canal"],
    structure_2019["part_CA_%"],
    marker="o",
    linewidth=2,
    color="#c42626"
    )
    ax2.set_ylabel("Part chiffre d'affaires (%)")

    ax1.set_title("Volume vendu 2019 (tonnes) + Part CA (%)")

    plt.tight_layout()
    st.pyplot(fig)

def kpIs_volume_collecte_France():
    st.title("KPIs")
    st.markdown(
    """
    <style>
    [data-testid="stMetricLabel"] {
        color: white !important;
    }
    [data-testid="stMetricValue"] {
        color: white !important;
    }
    .stSelectbox label {
        color: white !important;
    }
    h2, h3 {
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True
    )

    st.markdown(
    """
    <div style="
        background-color: white;
        color: #222;
        padding: 30px;
        border-radius: 12px;
        margin: 30px auto;
        width: 100%;
        font-size: 15px;
        line-height: 1.7;
        box-shadow: 0px 3px 10px rgba(0,0,0,0.12);
    ">

    <div style="font-size:18px; font-weight:700; color:#222; margin-bottom:12px;">
      Méthodologie
    </div>

    <ul style="margin-top:0;">
      <li>La collecte France 2019 (47,13 tonnes) provient du dataset analysé.</li>
      <li>La part France est calculée comme : Part France = Collecte France 2019 / Collecte Monde 2019</li>
      <li>Les années 2020 à 2023 sont projetées en appliquant cette part constante à l’évolution de la collecte mondiale (impact COVID inclus).</li>
    </ul>

    <div>
      Cette approche permet de maintenir une cohérence proportionnelle entre la dynamique mondiale et l’estimation française.
    </div>

    </div>
    """,
    unsafe_allow_html=True
)

    collecte_monde = {
        2019: 29005,
        2020: 18800,
        2021: 15944,
        2022: 14768,
        2023: 16855,
        2024: 17100,  # réel (rapport 2024)
    }

    collecte_france_2019 = 47.13
    part_france = collecte_france_2019 / collecte_monde[2019]

    collecte_france = {
        2019: collecte_france_2019,
        2020: collecte_monde[2020] * part_france,
        2021: collecte_monde[2021] * part_france,
        2022: collecte_monde[2022] * part_france,
        2023: collecte_monde[2023] * part_france,
        2024: collecte_monde[2024] * part_france,
    }

    years = [2019, 2020, 2021, 2022, 2023, 2024]

    annee = st.selectbox("Choisir l'année", years, index=0)

    col1, col2, col3 = st.columns(3)
    col1.metric(f"Collecte Monde {annee}", f"{collecte_monde[annee]:,.0f} t")
    col2.metric(f"Collecte France {annee}", f"{collecte_france[annee]:.2f} t")
    col3.metric(f"Part France {annee}",f"{(collecte_france[annee] / collecte_monde[annee]) * 100:.3f} %")

    france_values = [collecte_france[y] for y in years]

    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(years, france_values, marker="o", linewidth=2, color="red")

    ax.set_title("Projection collecte textile France (réf. 2019)", fontsize=12)
    ax.set_xlabel("Année", fontsize=10)
    ax.set_ylabel("Tonnes", fontsize=10)
    ax.tick_params(axis="both", labelsize=9)

    ax.set_xticks(years)
    ax.grid(alpha=0.2)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)

    st.pyplot(fig)

# ROUTAGE
if add_radio == "Presentation":
    add_bg_from_local("image_fond.jpg")
    accueil()

elif add_radio == "Base des donnees":
    add_bg_from_local("image_fond.jpg")
    base_des_donnees()

elif add_radio == "kpIs volume vente France":
    fond_vert()
    kpIs_volume_Vente_France()

elif add_radio == "kpIs volume collecte France":
    fond_vert()
    kpIs_volume_collecte_France()