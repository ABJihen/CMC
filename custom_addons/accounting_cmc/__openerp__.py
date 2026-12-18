# -*- coding: utf-8 -*-
{
    'name': "accounting_cmc",

    'summary': """
    add sum field in account invoice
       """,

    'description': """
       adapter les fontions de calsul pour utiliser le taux de devise de vente dans la conversion des montants
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['account','currency_cmc'],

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