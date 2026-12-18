# -*- coding: utf-8 -*-
{
    'name': "Report Qweb BL Template B",

    'summary': """Report BL Template B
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
    'depends': ['stock','report','amount_to_text_fr'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'report.xml',
        'views/layout.xml',
        'views/report_blb.xml',
        'views/report_blmail.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
} 
 
