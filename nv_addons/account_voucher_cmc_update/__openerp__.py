# -*- coding: utf-8 -*-
{
    'name': "UPDATE CUSTOMER VOUCHER",

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'customer_portfolio_update','supplier_rs'],

    # always loaded
    'data': [
        #'security/currency_cmc_security.xml',
        #'security/ir.model.access.csv',
        #'templates.xml',
        'views/account_voucher_view.xml',
        'views/save_cx5_file_wizard_view.xml'
        
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}