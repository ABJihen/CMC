# -*- coding: utf-8 -*-
{
    'name': "block impayer",

    'summary': """
       """,

    'description': """
       
    """,

    'author': "KHATERCHI OLFA",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account_voucher','partner_cmc','partner_risk_insurance','customer_portfolio_cmc'],

    # always loaded
    'data': [

        
        'update_classification_c5.xml',
        
        #'ir.model.access.csv',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}