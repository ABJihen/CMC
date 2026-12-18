{
    'name': 'Impression Caisse',
    'version': '8.0.1.0',
    'category': 'Accounting & Finance',
    'sequence': 1,

    'description': "Impression Caisse",
    'author': 'ICC - ABIDI Jihen',
    'website': 'www.cmctunisia.ccom',

    'depends': ['account','bank_cash'],
    'data': [
        'account_bank_statement_report.xml',

        'views/report_bankstatement.xml',
    ],
    'installable': True,
    'auto_install': False,
}
