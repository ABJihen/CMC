# -*- coding: utf-8 -*-
{
    'name': "Report Qweb BL Template C",

    'summary': """Report BL Template C
        """,

    'description': """
        
    """,

    'author': "Christine Confection",
    'website': "http://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['stock','report'],

    # always loaded
    'data': [
        'security/format_paper_security.xml',
        'report.xml',
        'views/layout.xml',
        'views/report_bla.xml',
        'views/menu.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
} 
 
