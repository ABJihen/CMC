# -*- coding: utf-8 -*-
{
    'name': "partner_cmc",

    'summary': """
        inherit partner model""",

    'description': """
       add some column to res_partner table 
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'report','warranty_check'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        #'templates.xml',
        'security/partner_cmc_security.xml',
        'data/account_partner_data.xml',
        'views/partner_cmc_view.xml',
        'views/account_partner_view.xml',
        'report/report.xml',
        'report/report_account_partner.xml'

    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}