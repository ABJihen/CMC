# -*- coding: utf-8 -*-
{
    'name': "SALE ORDER FIX PRICE",


    'description': """
        DON'T CHANGE PRICE WHEN CHANGING QUANTITY
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Manufacturing',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base',"sale_stock"],

    # always loaded
    'data': [        
        'views/sale_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}