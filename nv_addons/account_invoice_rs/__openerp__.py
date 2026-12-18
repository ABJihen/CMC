# -*- coding: utf-8 -*-
{
    'name': "ALERTE RS",

    'summary': """
        ALERTE RSSS
        """,

    'description': """
        ALERTE RSS

    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','partner_cmc','stock_account','stock','account_cancel','sale_stock', 'report_xls','account_voucher','stock_cmc'],

    # always loaded
    'data': [
        
        'views/cron_data.xml',
        'report/account_invoice_rs_list_xls.xml',
        

    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}