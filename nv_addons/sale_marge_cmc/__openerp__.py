# -*- coding: utf-8 -*-
{
    'name': "SALE MARGIN CONTROL",

    'summary': """
       """,

    'description': """
       
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','stock','stock_account','report','amount_to_text_fr','sale_cmc'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'security/sale_cmc_security.xml',
        # 'security/ir.model.access.csv',
        # 'views/sale_cmc_sequence.xml',
        # 'templates.xml',
        # 'report.xml',        
        'views/sale_cmc_view.xml',
        # 'views/report_devismail.xml',
        # 'views/sale_cmc_workflow.xml',
        # 'views/layout.xml',
        # 'data/parameter_data.xml',
        # 'views/report_devismailwithoutproductref.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        # 'demo.xml',
    ],
}