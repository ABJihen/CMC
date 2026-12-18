# -*- coding: utf-8 -*-
{
    'name': "stock_cmc",

    'summary': """
       adapter stock
       """,

    'description': """
      ajout de quelque champs
      maj prix de revient
      double sequence pr les bl
    """,
    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock','purchase','stock_account','declaration_cmc','product_cmc'],

    # always loaded
    'data': [
     #  'security/ir.model.access.csv',
        'security/stock_cmc_security.xml',
        'templates.xml',
        'wizard/wizard.xml',
        'views/stock_cmc_view.xml',
        'views/report_stockpicking.xml',
        'views/stock_cmc_sequence.xml',

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
    #'css': ['static/src/css/barcode.css']
}