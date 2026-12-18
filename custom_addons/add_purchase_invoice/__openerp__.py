# -*- coding: utf-8 -*-
{
    'name': "add_purchase_invoice",

    'summary': """
       ajouter une commande d'achat dans une facture frs""",

    'description': """
        ajouter l'option pour permettre d'ajouter une commande d'achat à une facture brouillon
    """,

    'author': "CCI Service",
    'website': "http://www.cci-service.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','purchase'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}