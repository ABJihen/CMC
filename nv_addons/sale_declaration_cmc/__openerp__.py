# -*- coding: utf-8 -*-
{
    'name': "sale_declaration",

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
    'depends': ['base','account','sale_declaration'],

    # always loaded
    'data': [
        'views/invoice.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}