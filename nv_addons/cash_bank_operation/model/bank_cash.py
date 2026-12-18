from openerp import models, api
from openerp.osv import fields, osv
from openerp.tools.translate import _
from openerp import fields as fields2
import datetime
from openerp.exceptions import except_orm, Warning, RedirectWarning
import logging
_logger = logging.getLogger(__name__)



class bank_statement_user(osv.osv):
    _name = "bank.statement.user"
    
    name = fields2.Char(string='Name')

class account_bank_statement_line(osv.osv):
    _inherit = "account.bank.statement.line"
    

    op_number = fields2.Char(string='Operation Number')
    op_number_seq = fields2.Integer(string='Operation Number Seq')
    user_id= fields2.Many2one('bank.statement.user', string='User')
    code=fields2.Char(related='journal_id.code', string='Code Journal')


class account_bank_statement(osv.osv):
    _inherit = "account.bank.statement"
    

    '''@api.one
    @api.onchange('name')
    def _onchange_name(self):
        _logger.info('self: %s',self)
        if self.name:
            'self.reply_to = self.type.default_reply_to'
            _logger.info('self: %s',self)'''
    
    def write(self, cr, uid, ids, vals, context=None):
        #_logger.info('write')
        env = api.Environment(cr, uid, context={})
        for statement in self.browse(cr, uid, ids, context=context):
            #_logger.info('statement: %s',statement.journal_id.code)
            #_logger.info('statement: %s',statement.line_ids)
            #_logger.info('statement: %s',len(statement.line_ids))
            seq_lines=env['account.bank.statement.line'].search([('statement_id', '=', statement.id), 
                                                                 '|',('op_number_seq', '!=', 0),('op_number_seq', '!=', False)
                                                                 ], order='op_number_seq desc', limit=1)
            #for statement_id in self.browse(cr, uid, ids, context=context):
            #_logger.info('seq_lines: %s',seq_lines)
            if seq_lines:
                num=seq_lines[0].op_number_seq
            else:
                num=0
            
            lines=env['account.bank.statement.line'].search([('statement_id', '=', statement.id), 
                                                                 '|',('op_number_seq', '=', 0),('op_number_seq', '=', False)
                                                                 ],order='date')
            for line in lines:
                line.write({
                    'op_number_seq':num+1,
                    'op_number':str(datetime.datetime.now().year)+'/'+str(num+1).zfill(3),
                    })
                num=num+1
            #_logger.info('num: %s',num)
            #_logger.info('vals: %s',vals)
        res = super(account_bank_statement, self).write(cr, uid, ids, vals, context=context)
        
        

        '''for statement in self.browse(cr, uid, ids, context=context):
            book_cleared = env['receipt.book'].search(
                [('number_start_int', '<=', statement.receipt_number), ('number_end_int', '>=', statement.receipt_number),
                 ('state', '=', 'cleared')])
            book = env['receipt.book'].search(
                [('number_start_int', '<=', statement.receipt_number), ('number_end_int', '>=', statement.receipt_number),
                 ('state', '=', 'assigned')])
            account=env['account.voucher'].search( [('receipt_number','=',statement.receipt_number)])
            account_state_line = env['account.bank.statement.line'].search([('receipt_number', '=', statement.receipt_number), ('id','!=',statement.id)])'''
            
        #raise except_orm('This receipt number already exist in cash payment')
        return res
