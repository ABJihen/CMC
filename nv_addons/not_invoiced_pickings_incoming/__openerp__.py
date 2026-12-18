# -*- coding: utf-8 -*-
{
    'name': "ALERTE BR NON FACTUREES",

   
    'description': """
        ALERTE BR NON FACTUREES

    """,

    'author': "Olfa Khaterchi",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','sale_stock','stock_cmc', 'report_xls'],

    # always loaded
    'data': [
        
        'views/cron.xml',
        'report/not_invoiced_pickings_incoming.xml',
        

    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}