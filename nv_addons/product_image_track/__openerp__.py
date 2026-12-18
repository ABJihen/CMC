# -*- coding: utf-8 -*-
{
    'name': "PRODUCTS TRACK IMAGE CHANGE",

    'summary': """
       PRODUCTS TRACK IMAGE CHANGE""",

    'description': """
        PRODUCTS TRACK IMAGE CHANGE
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base',"product","product_cmc"],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        #'views/product_data.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}