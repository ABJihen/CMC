from openerp import models, api
from openerp.osv import fields, osv
from openerp.tools.translate import _
from openerp import fields as fields2
from openerp.exceptions import except_orm, Warning, RedirectWarning

import openerp.addons.decimal_precision as dp

class account_bank_statement_line(osv.osv):
    _inherit = "account.bank.statement.line"
    _defaults = {
        'date': fields.date.context_today,
    }

    @api.one
    def _get_cumulative_balance(self):
        total = self.statement_id.balance_start
        lines = self.statement_id.line_ids.sorted(key=lambda r: r.date).filtered(lambda l:l.date <= self.date)
        if lines:
            for line in lines:
                total += line.amount
                if line.id == self.id:
                    break
            self.cumulative_balance = total


    receipt_number = fields2.Integer(string='Number of Receipt', default=None)
    cumulative_balance = fields2.Float(string='Cumulative balance', compute='_get_cumulative_balance', digits= dp.get_precision('Account'), readonly=True, store=False)

    def on_change_amount(self, cr, uid, ids,amount):
        value = {}
        warning = {}
        if(amount>2000):
            warning = {
                'title': _('Warning!'),
                'message' : _('Attention!! The amount is >2000')
            }
        return {'warning': warning, 'value': value}

    @api.multi
    def print_cash_voucher(self):
        assert len(self) == 1, 'This option should only be used for a single id at a time.'
        return self.env['report'].get_action(self, 'bank_cash.report_cash_voucher')

    def write(self, cr, uid, ids, vals, context=None):
        res = super(account_bank_statement_line, self).write(cr, uid, ids, vals, context=context)
        env = api.Environment(cr, uid, context={})

        for statement in self.browse(cr, uid, ids, context=context):
            book_cleared = env['receipt.book'].search(
                [('number_start_int', '<=', statement.receipt_number), ('number_end_int', '>=', statement.receipt_number),
                 ('state', '=', 'cleared')])
            book = env['receipt.book'].search(
                [('number_start_int', '<=', statement.receipt_number), ('number_end_int', '>=', statement.receipt_number),
                 ('state', '=', 'assigned')])
            account=env['account.voucher'].search( [('receipt_number','=',statement.receipt_number)])
            account_state_line = env['account.bank.statement.line'].search([('receipt_number', '=', statement.receipt_number), ('id','!=',statement.id)])
            if statement.receipt_number:
                if not book:
                    raise except_orm(_('This receipt number is not found in receipt book'), _(statement.receipt_number))
                    return False
                if book_cleared:
                    raise except_orm(_('This receipt number already exist in receipt book where state is cleared'),
                                     _(book_cleared.seq_number))
                    return False
                if account:
                    raise except_orm(_('This receipt number already exist in other customer payment'), _(account[0].number))
                    return False
                if account_state_line:
                    raise except_orm(_('This receipt number already exist in cash payment'), _(account_state_line.statement_id.name))
                    return False
        return res
class account_bank_statement(osv.osv):
    _inherit = "account.bank.statement"

    def _end_balance(self, cursor, user, ids, name, attr, context=None):
        res = {}
        for statement in self.browse(cursor, user, ids, context=context):
            res[statement.id] = statement.balance_start
            for line in statement.line_ids:
                res[statement.id] += line.amount
        return res

    def _get_statement(self, cr, uid, ids, context=None):
        result = {}
        for line in self.pool.get('account.bank.statement.line').browse(cr, uid, ids, context=context):
            result[line.statement_id.id] = True
        return result.keys()
    _columns = {
        'balance_end': fields.function(_end_balance,
                store = {
                    'account.bank.statement': (lambda self, cr, uid, ids, c={}: ids, ['line_ids','move_line_ids','balance_start'], 10),
                    'account.bank.statement.line': (_get_statement, ['amount'], 10),
                },
                string="Computed Balance",digits_compute=dp.get_precision('Account'), help='Balance as calculated based on Opening Balance and transaction lines'),
    }

    def write(self, cr, uid, ids, vals, context=None):
        res = super(account_bank_statement, self).write(cr, uid, ids, vals, context=context)
        account_bank_statement_line_obj = self.pool.get('account.bank.statement.line')
        for statement in self.browse(cr, uid, ids, context):
            for idx, line in enumerate(statement.line_ids):
                account_bank_statement_line_obj.write(cr, uid, [line.id], {'sequence': idx + 1}, context=context)
            if (statement.journal_id.type in ('cash',)):
                if(statement.balance_end_real < 0):
                    raise osv.except_osv(_('Error!'), _('The statement balance is incorrect! The balance end must be positive'))
        return res
    def button_confirm_cash(self, cr, uid, ids, context=None):
        absl_proxy = self.pool.get('account.bank.statement.line')

        TABLES = ((_('Profit'), 'profit_account_id'), (_('Loss'), 'loss_account_id'),)

        for obj in self.browse(cr, uid, ids, context=context):
            if  obj.balance_end_real < 0 and obj.journal_id.type in ('cash',):
                raise osv.except_osv(_('Error!'), _('The statement balance is incorrect! The balance end must be positive'))
            if obj.difference == 0.0:
                continue
            elif obj.difference < 0.0:
                account = obj.journal_id.loss_account_id
                name = _('Loss')
                if not obj.journal_id.loss_account_id:
                    raise osv.except_osv(_('Error!'), _('There is no Loss Account on the journal %s.') % (obj.journal_id.name,))
            else: # obj.difference > 0.0
                account = obj.journal_id.profit_account_id
                name = _('Profit')
                if not obj.journal_id.profit_account_id:
                    raise osv.except_osv(_('Error!'), _('There is no Profit Account on the journal %s.') % (obj.journal_id.name,))

            values = {
                'statement_id' : obj.id,
                'journal_id' : obj.journal_id.id,
                'account_id' : account.id,
                'amount' : obj.difference,
                'name' : name,
            }
            absl_proxy.create(cr, uid, values, context=context)

        return super(account_bank_statement, self).button_confirm_bank(cr, uid, ids, context=context)
