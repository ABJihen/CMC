# -*- coding: utf-8 -*-
{
    'name': "Purchase CMC",

    'summary': """""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Christine Confection",
    'website': "http://www.christineconfection.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['purchase','account_invoice_cmc','declaration_cmc','stock_cmc','web_m2o_enhanced-master','partner_cmc','stock_picking_generate_quotation'],

    # always loaded
    'data': [
        #'security/ir.model.access.csv',
        'security/purchase_cmc_security.xml',
        'templates.xml',
        'views/purchase_cmc.xml',
        'views/account_cmc.xml',
        'views/purchase_cmc_workflow.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo.xml',
    ],
}