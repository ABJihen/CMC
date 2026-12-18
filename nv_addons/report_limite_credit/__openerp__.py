# -*- coding: utf-8 -*-
{
    'name': "Report limite credit",

    'summary': """Report limite credit
        """,

    'description': """
        
    """,

    'author': "olfa khaterchi",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['indicators'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
     
        'views/views.xml',
        'views/report.xml',
        'views/report_tunover_assurance.xml',
        
    ],
    # only loaded in demonstration mode
    'demo': [
    ],
} 