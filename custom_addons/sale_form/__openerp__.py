# -*- coding: utf-8 -*-
{
    'name': "sale_form",

    'summary': """
        Fiche de vente""",

    'description': """
       Fiche de vente
    """,


    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'sale','product_cmc','partner_cmc','partner_risk_insurance'],

    # always loaded
    'data': [
        'security/sale_form_security.xml',
        'security/ir.model.access.csv',
        'views/sale_form_view.xml',
        'report/report.xml',
        'report/report_sale_form.xml',
        'data/sale_form_sequence.xml',
        'report/report_voucher_assembly.xml'
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}