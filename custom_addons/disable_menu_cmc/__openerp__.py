# -*- coding: utf-8 -*-
{
    'name': "disable_menu_cmc",

    'summary': """
        disable not used menu in cmc""",

    'description': """
       add group to disable not used menu in cmc
    """,

    'author': "CCI Services",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','crm','sale','purchase','product_margin','stock','stock_account','account'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'templates.xml',
        'security/group_disable_menu.xml',
        'views/disable_menu_views.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}