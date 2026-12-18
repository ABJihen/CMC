# -*- coding: utf-8 -*-
{
    'name': "stock_invoice_state",

    'summary': """
       adapter stock
       """,
    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock_cmc'],

    # always loaded
    'data': [
        'wizard/wizard.xml',
        'views/stock_cmc_view.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
    #'css': ['static/src/css/barcode.css']
}