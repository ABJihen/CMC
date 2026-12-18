# -*- coding: utf-8 -*-
{
    'name': "ACCOUTING ACCESS",

    'summary': """
       """,

    'description': """
       
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','accounting_reporting','stock','salesman_cmc'],

    # always loaded
    'data': [
        'security/accounting_security.xml',
        'views/menu_view.xml',
        #'views/account_invoice_view.xml',
        #'views/stock_picking_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}