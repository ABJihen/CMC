# -*- coding: utf-8 -*-
{
    'name': "DELIVERY PROGRAM",

    'summary': """
        create carrier program
        select picking
        print carrier""",

    'description': """
        Create and print carrier program
    """,


    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock','recovery_program','stock_cmc','delivery_carrier','web_one2many_selectable'],

    # always loaded
    'data': [
        'views/res_partner_view.xml',
        'views/delivery_program_wizard_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
}