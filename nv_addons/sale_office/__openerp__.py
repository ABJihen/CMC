# -*- coding: utf-8 -*-
{
    'name': "SALE OFFICE",


    'description': """
        EDIT ASSIGNED FIELD,
        ADD DOMAIN TO OFFICE ORDER NUMBER IN SALE ORDER,
        ADD OFFICE ORDER REPORT
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Manufacturing',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','sale_stock','sale_cmc','sale_office_order'],

    # always loaded
    'data': [        
        'views/sale_view.xml',
        'wizard/office_order_wizard_view.xml',
        'views/message_order_sequence.xml',
        'views/message_order_view.xml',
        'wizard/mail_to_office_order_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}