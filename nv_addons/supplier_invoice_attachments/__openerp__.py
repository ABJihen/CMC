# -*- coding: utf-8 -*-

{
    'name': 'Téléchargement pièces jointes factures fournisseurs',
    'version': '8.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Télécharger les pièces jointes des factures fournisseurs entre deux dates',
    'description': """
Téléchargement des pièces jointes des factures fournisseurs.

Permet de :
- sélectionner une date de début et une date de fin ;
- rechercher les factures fournisseurs ;
- récupérer leurs pièces jointes ;
- générer un fichier ZIP ;
- télécharger le ZIP.
    """,
    'author': 'ABIDI Jihen',
    'depends': [
        'account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/wizard_view.xml',
    ],
    'installable': True,
    'application': False,
}