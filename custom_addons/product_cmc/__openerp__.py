# -*- coding: utf-8 -*-
{
    'name': "product_cmc",

    'summary': """
       add some field""",

    'description': """
        baracode, ..
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base',"product",'stock','stock_account','currency_cmc'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'templates.xml',
        'views/product_cmc_view.xml',
        'product_cmc_sequence.xml',
        'security/product_cmc_security.xml',
        'views/product_data.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}