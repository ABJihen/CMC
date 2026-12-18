# -*- coding: utf-8 -*-
{
    'name': "stock_double_confirmation_cmc",

    'summary': """
        ajout bouton import quantity and enter quantité dans la vue bon du livraison""",

    'description': """
        ajout d'une etape de confirmation des bon de livraison pour saisir les quantites a livrer ou l'importer par code a barre
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['stock_quantity_confirmed_cmc'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'templates.xml',
        'views/stock_double_confirmation_cmc_view.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}