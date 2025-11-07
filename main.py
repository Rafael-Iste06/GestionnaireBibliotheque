import sqlite3
from datetime import datetime
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QLabel, QTableWidget, QTableWidgetItem, QHeaderView, QFormLayout, QMessageBox
from PyQt5.QtGui import QPalette, QColor, QFont
from PyQt5.QtCore import Qt

# Connexion à la base de données
conn = sqlite3.connect("bibliotheque.db")
cursor = conn.cursor()

# Création des tables
cursor.execute('''CREATE TABLE IF NOT EXISTS livres (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    titre TEXT NOT NULL,
                    auteur TEXT NOT NULL,
                    disponible INTEGER DEFAULT 1)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS emprunts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_livre INTEGER,
                    emprunteur TEXT NOT NULL,
                    date_emprunt TEXT,
                    date_retour TEXT,
                    FOREIGN KEY(id_livre) REFERENCES livres(id))''')

conn.commit()

# Fonctions du programme
def ajouter_livre():
    titre = entry_titre.text()
    auteur = entry_auteur.text()
    if titre and auteur:
        cursor.execute("INSERT INTO livres (titre, auteur) VALUES (?, ?)", (titre, auteur))
        conn.commit()
        QMessageBox.information(window, "Succès", f"Livre ajouté : {titre} de {auteur}")
        lister_livres()
        # Réinitialiser les champs
        entry_titre.clear()
        entry_auteur.clear()
    else:
        QMessageBox.warning(window, "Erreur", "Veuillez remplir tous les champs.")

def lister_livres():
    tree_livres.setRowCount(0)
    cursor.execute("SELECT * FROM livres")
    livres = cursor.fetchall()
    for livre in livres:
        rowPosition = tree_livres.rowCount()
        tree_livres.insertRow(rowPosition)
        statut = "Disponible" if livre[3] else "Emprunté"
        tree_livres.setItem(rowPosition, 0, QTableWidgetItem(livre[1]))  # Titre
        tree_livres.setItem(rowPosition, 1, QTableWidgetItem(livre[2]))  # Auteur
        tree_livres.setItem(rowPosition, 2, QTableWidgetItem(statut))  # Statut

def emprunter_livre():
    id_livre = entry_id_livre_emprunt.text()
    emprunteur = entry_emprunteur.text()
    if id_livre and emprunteur:
        cursor.execute("SELECT disponible FROM livres WHERE id = ?", (id_livre,))
        livre = cursor.fetchone()
        if livre and livre[0] == 1:
            date_emprunt = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("INSERT INTO emprunts (id_livre, emprunteur, date_emprunt) VALUES (?, ?, ?)", (id_livre, emprunteur, date_emprunt))
            cursor.execute("UPDATE livres SET disponible = 0 WHERE id = ?", (id_livre,))
            conn.commit()
            QMessageBox.information(window, "Succès", f"Livre {id_livre} emprunté par {emprunteur}")
            lister_livres()
            # Réinitialiser les champs
            entry_id_livre_emprunt.clear()
            entry_emprunteur.clear()
        else:
            QMessageBox.warning(window, "Erreur", "Livre non disponible ou inexistant.")
    else:
        QMessageBox.warning(window, "Erreur", "Veuillez entrer l'ID du livre et le nom de l'emprunteur.")

def retourner_livre():
    id_livre = entry_id_livre_retour.text()
    if id_livre:
        cursor.execute("SELECT * FROM emprunts WHERE id_livre = ? AND date_retour IS NULL", (id_livre,))
        emprunt = cursor.fetchone()
        if emprunt:
            date_retour = datetime.now().strftime("%Y-%m-%d")
            cursor.execute("UPDATE emprunts SET date_retour = ? WHERE id = ?", (date_retour, emprunt[0]))
            cursor.execute("UPDATE livres SET disponible = 1 WHERE id = ?", (id_livre,))
            conn.commit()
            QMessageBox.information(window, "Succès", f"Livre {id_livre} retourné avec succès.")
            lister_livres()
            # Réinitialiser le champ
            entry_id_livre_retour.clear()
        else:
            QMessageBox.warning(window, "Erreur", "Aucun emprunt en cours pour ce livre.")
    else:
        QMessageBox.warning(window, "Erreur", "Veuillez entrer l'ID du livre.")

def supprimer_livre():
    id_livre = entry_id_livre_suppression.text()
    if id_livre:
        cursor.execute("SELECT * FROM livres WHERE id = ?", (id_livre,))
        livre = cursor.fetchone()
        if livre:
            cursor.execute("DELETE FROM livres WHERE id = ?", (id_livre,))
            conn.commit()
            QMessageBox.information(window, "Succès", f"Livre avec ID {id_livre} supprimé.")
            lister_livres()
            entry_id_livre_suppression.clear()
        else:
            QMessageBox.warning(window, "Erreur", "Livre introuvable.")
    else:
        QMessageBox.warning(window, "Erreur", "Veuillez entrer l'ID du livre à supprimer.")

# Création de l'application
app = QApplication(sys.argv)

# Fenêtre principale
window = QWidget()
window.setWindowTitle("Gestion de Bibliothèque")
window.setGeometry(100, 100, 800, 600)

# Définition des couleurs et du style
window.setStyleSheet("""
    QWidget {
        background-color: #f0f0f0;
    }
    QLineEdit {
        background-color: #ffffff;
        border: 1px solid #b0b0b0;
        padding: 8px;
        border-radius: 5px;
        font-size: 14px;
    }
    QPushButton {
        background-color: #1976D2;  /* Bleu plus foncé par défaut */
        color: white;
        padding: 10px 20px;
        font-size: 16px;
        border-radius: 5px;
        border: none;
    }
    QPushButton:hover {
        background-color: #1565C0;  /* Bleu plus foncé au survol */
    }
    QTableWidget {
        background-color: #ffffff;
        border: 1px solid #b0b0b0;
        font-size: 14px;
        padding: 10px;
        border-radius: 5px;
    }
    QTableWidget::item {
        padding: 10px;
    }
    QHeaderView::section {
        background-color: #e0e0e0;
        padding: 8px;
        border: 1px solid #b0b0b0;
    }
    QLabel {
        font-size: 16px;
        color: #333333;
        font-weight: bold;
    }
    QPushButton#btn_supprimer {
        background-color: #f44336;
        color: white;
        padding: 10px 20px;
        font-size: 16px;
        border-radius: 5px;
        border: none;
    }
    QPushButton#btn_supprimer:hover {
        background-color: #d32f2f;  /* Couleur plus foncée */
    }

    /* Style pour les boutons Emprunter et Retourner */
    QPushButton#btn_emprunter, QPushButton#btn_retourner {
        background-color: #1976D2;  /* Bleu plus foncé */
        color: white;
        padding: 10px 20px;
        font-size: 16px;
        border-radius: 5px;
        border: none;
    }
    QPushButton#btn_emprunter:hover, QPushButton#btn_retourner:hover {
        background-color: #1565C0;  /* Bleu plus foncé au survol */
    }

    /* Style spécifique pour le bouton Ajouter Livre */
    QPushButton#btn_ajouter {
        background-color: #4CAF50;  /* Vert */
        color: white;
        padding: 10px 20px;
        font-size: 16px;
        border-radius: 5px;
        border: none;
    }
    QPushButton#btn_ajouter:hover {
        background-color: #45a049;  /* Vert plus foncé au survol */
    }
""")


# Disposition de la fenêtre
layout_principal = QVBoxLayout(window)

# Ajout de livres
frame_ajout = QFormLayout()
layout_principal.addLayout(frame_ajout)

entry_titre = QLineEdit()
frame_ajout.addRow(QLabel("Titre du Livre :"), entry_titre)

entry_auteur = QLineEdit()
frame_ajout.addRow(QLabel("Auteur :"), entry_auteur)

btn_ajouter = QPushButton("Ajouter Livre")
btn_ajouter.clicked.connect(ajouter_livre)
btn_ajouter.setObjectName("btn_ajouter")  # Ajout de l'ID
layout_principal.addWidget(btn_ajouter)

# Section Suppression déplacée ici, après le bouton Ajouter
layout_suppression = QVBoxLayout()
layout_principal.addLayout(layout_suppression)

layout_suppression_1 = QHBoxLayout()
layout_suppression.addLayout(layout_suppression_1)
layout_suppression_1.addWidget(QLabel("ID du Livre à Supprimer :"))
entry_id_livre_suppression = QLineEdit()
entry_id_livre_suppression.setFixedWidth(1680)
layout_suppression_1.addWidget(entry_id_livre_suppression)

btn_supprimer = QPushButton("Supprimer Livre")
btn_supprimer.setObjectName("btn_supprimer")  # Ajout de l'ID
btn_supprimer.clicked.connect(supprimer_livre)
layout_suppression.addWidget(btn_supprimer)

# Liste des livres
tree_livres = QTableWidget()
tree_livres.setColumnCount(3)
tree_livres.setHorizontalHeaderLabels(["Titre", "Auteur", "Statut"])
tree_livres.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
layout_principal.addWidget(tree_livres)

# Section Emprunt
layout_emprunt = QVBoxLayout()
layout_principal.addLayout(layout_emprunt)

layout_emprunt_1 = QHBoxLayout()
layout_emprunt.addLayout(layout_emprunt_1)
layout_emprunt_1.addWidget(QLabel("ID du Livre à Emprunter :"))
entry_id_livre_emprunt = QLineEdit()
entry_id_livre_emprunt.setFixedWidth(1680)
layout_emprunt_1.addWidget(entry_id_livre_emprunt)

layout_emprunt_2 = QHBoxLayout()
layout_emprunt.addLayout(layout_emprunt_2)
layout_emprunt_2.addWidget(QLabel("Nom de l'Emprunteur :"))
entry_emprunteur = QLineEdit()
entry_emprunteur.setFixedWidth(1680)
layout_emprunt_2.addWidget(entry_emprunteur)

btn_emprunter = QPushButton("Emprunter")
btn_emprunter.clicked.connect(emprunter_livre)
btn_emprunter.setObjectName("btn_emprunter")  # Ajout de l'ID
layout_emprunt.addWidget(btn_emprunter)

# Section Retour
layout_retour = QVBoxLayout()
layout_principal.addLayout(layout_retour)

layout_retour_1 = QHBoxLayout()
layout_retour.addLayout(layout_retour_1)
layout_retour_1.addWidget(QLabel("ID du Livre à Retourner :"))
entry_id_livre_retour = QLineEdit()
entry_id_livre_retour.setFixedWidth(1680)
layout_retour_1.addWidget(entry_id_livre_retour)

btn_retourner = QPushButton("Retourner")
btn_retourner.clicked.connect(retourner_livre)
btn_retourner.setObjectName("btn_retourner")  # Ajout de l'ID
layout_retour.addWidget(btn_retourner)

# Lister les livres au démarrage
lister_livres()

# Ouvre la fenêtre en grand écran
window.showMaximized()

# Affichage de la fenêtre
window.show()

# Exécution de l'application
sys.exit(app.exec_())

# Fermeture de la connexion
conn.close()
