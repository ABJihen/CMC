# -*- coding: utf-8 -*-
{
    'name': "sale declaration update",

    'summary': """
        Declaration transit""",

    'description': """
        Module pour la gestion des declaration de vente
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','sale_declaration_cmc'],

    # always loaded
    'data': [
        'views/sale_declaration_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}