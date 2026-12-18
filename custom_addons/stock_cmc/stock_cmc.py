## -*- coding: utf-8 -*-

from openerp import models, exceptions,fields, osv, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import osv
from openerp.tools.float_utils import float_compare, float_round
from openerp.tools import DEFAULT_SERVER_DATETIME_FORMAT, DEFAULT_SERVER_DATE_FORMAT
import openerp

import time
from openerp import SUPERUSER_ID
from openerp import _

from openerp.exceptions import except_orm, Warning, RedirectWarning




class stock_picking(models.Model):
    _inherit = "stock.picking"    
    _order = "id desc"

    @api.one
    @api.depends('state')
    def _get_colis(self):    
        product_categ_obj = self.env['product.category']
        pick=self
        colis=0
        is_classe=0
        if pick.picking_type_code=='outgoing':
            if pick.state=='done': 
                sqlstr="""  SELECT  pt.categ_id as categ, sum(sm.product_qty) as product_qty_out, pt.classe                                            
                            FROM stock_move sm,  stock_picking sp, product_product pp , product_template pt                   
                            WHERE  sm.picking_id=sp.id and pp.id=sm.product_id and pt.id=pp.product_tmpl_id and sp.state=%s and sm.picking_id = %s
                            GROUP BY pt.categ_id,pt.classe
                        """
                self._cr.execute(sqlstr, ('done',pick.id))
                for r in self._cr.fetchall():                         
                    categ=product_categ_obj.browse(r[0])
                    classe=product_categ_obj.browse(r[2])
                    classe_colis=0
                    categ_colis=0
                    sm_colis=0 
                    if(categ.colis>0):
                        categ_colis=categ.colis
                    elif(classe.colis>0):
                        classe_colis=classe.colis

                    if(categ_colis>0):                  
                        sm_colis=int(r[1]/categ_colis)
                    elif(classe_colis>0):                  
                        sm_colis=int(r[1]/classe_colis)

                    if sm_colis==0 and r[1]>0 and categ_colis>0:
                        sm_colis=1    
                    elif(sm_colis==0 and classe_colis>0):
                        is_classe=1                         
                    colis=colis + sm_colis  
        self.nb_colis_calculated =colis +is_classe
        
    
    @api.one
    @api.depends('state')
    def _get_poids(self):           
        product_categ_obj = self.env['product.category']
        pick=self 
        poids=0.0
        is_classe=0
        if pick.picking_type_code=='outgoing':
            if pick.state=='done': 
                sqlstr="""  SELECT pt.categ_id as categ, sum(sm.product_qty) as product_qty_out, pt.classe
                            FROM stock_move sm,  stock_picking sp, product_product pp , product_template pt,
                            product_uom_categ, product_uom
                            WHERE sm.picking_id=sp.id and pp.id=sm.product_id and pt.id=pp.product_tmpl_id 
                            and sp.state=%s and sm.picking_id = %s and pt.uom_id=product_uom.id
                            and product_uom.category_id=product_uom_categ.id
                            and (product_uom_categ.name!='Weight' and product_uom_categ.name!='Poids')
                            GROUP BY pt.categ_id,pt.classe
                        """
                self._cr.execute(sqlstr, ('done',pick.id))
                for r in self._cr.fetchall():                         
                    categ=product_categ_obj.browse(r[0])
                    classe=product_categ_obj.browse(r[2])
                    classe_colis=0
                    categ_poids=0
                    sm_poids=0 
                    categ_poids=0
                    classe_poids=0
                    categ_colis=0
                    classe_colis=0
                    if(categ.colis>0):
                        categ_poids=categ.poids
                        categ_colis=categ.colis
                    elif(classe.colis>0):
                        classe_poids=classe.poids
                        classe_colis=classe.colis

                    if(categ_colis>0):                  
                        sm_poids=(categ_poids/categ_colis)*r[1]
                    elif(classe_colis>0):                  
                        sm_poids=(classe_poids/classe_colis)*r[1]

                    if sm_poids<0.001 and r[1]>0 and categ_poids>0:
                        sm_poids=0.5    
                    elif(sm_poids<0.001 and classe_colis>0):
                        is_classe=0.5
                    poids=poids + sm_poids                     
                for move in pick.move_lines:
                    if (move.product_id):
                        unit_categ=move.product_id.uom_id.category_id
                        if(unit_categ.name=='Weight' or unit_categ.name=='Poids'):
                            qty_coverted=move.product_qty
                            poids=poids+qty_coverted
                        if(unit_categ.name !='Poids') and (move.product_weight>0.0):
                            poids=poids+move.product_weight
                            
        self.poids_brut_calculated =round(poids+ is_classe,3)  

   
    
    @api.one
    @api.depends('state')     
    def _get_amount_total(self):
        total=0.0
        if self.picking_type_code in('outgoing','incoming'):
            for move in self.move_lines:
                if move.discount>0:
                    tot_line=(move.price * move.product_uom_qty * (100 - move.discount)) /100
                else:
                    tot_line=move.price * move.product_uom_qty
                total=tot_line+total
        self.amount_total=total

    @api.one
    @api.depends('company_id')
    def _get_sale_currency_id(self):
        self.currency_id=self.company_id.sale_price_currency_id.id



    sending_date = fields.Date(string='Date envoie')
    date_reprise = fields.Date(string='Date reprise')
    internal_number = fields.Char(string='Internal Number',default='/', copy=False, size= 32, readonly=True, )
    amount_total = fields.Float(compute='_get_amount_total',  digits= dp.get_precision('Product Price'), readonly=True, string="Total",)
    currency_id = fields.Many2one('res.currency', compute='_get_sale_currency_id', string='Currency',store=False)
    resident = fields.Selection(related='partner_id.resident', selection=[("R", "Resident"),("N", "Non Resident")], store=False, string ='Resident')
    state_id = fields.Many2one(related='partner_id.state_id', readonly=True, store=False, string='Region')
    type_declaration = fields.Selection([('fin_mois', 'Fin du mois'),('directe', 'Directe'), ('not_declaration', 'Not declaration')], string='Type de declaration',  select=True,copy=False, track_visibility='onchange',states={'done':[('readonly',True)]})
    nb_colis_calculated = fields.Float(compute='_get_colis', string='Colis calculated', store=False,) 
    poids_brut_calculated = fields.Float(compute='_get_poids', string='Poids calculated', store=False,)
    nb_colis = fields.Float(string='Colis')
    customs_number = fields.Char(string='Customs Number', copy=False, states={'done': [('readonly', True)]})
    #flag_control = fields.Boolean('control')


    def _create_backorder(self, cr, uid, picking, backorder_moves=[], context=None):
        # Move all non-done lines into a new backorder picking. If the key 'do_only_split' is given in the context, then move all lines not in context.get('split', []) instead of all non-done lines.

        if not backorder_moves:
            backorder_moves = picking.move_lines
        backorder_move_ids = [x.id for x in backorder_moves if x.state not in ('done', 'cancel')]
        if 'do_only_split' in context and context['do_only_split']:
            backorder_move_ids = [x.id for x in backorder_moves if x.id not in context.get('split', [])]

        if backorder_move_ids:
            backorder_id = self.copy(cr, uid, picking.id, {
                'name': '/',
                'move_lines': [],
                'pack_operation_ids': [],
                'backorder_id': picking.id,
            })
            backorder = self.browse(cr, uid, backorder_id, context=context)
            self.message_post(cr, uid, picking.id, body=_("Back order <em>%s</em> <b>created</b>.") % (backorder.name), context=context)
            move_obj = self.pool.get("stock.move")
            move_obj.write(cr, uid, backorder_move_ids, {'picking_id': backorder_id}, context=context)

            self.write(cr, uid, [picking.id], {'date_done': time.strftime(DEFAULT_SERVER_DATETIME_FORMAT)}, context=context)
            self.action_confirm(cr, uid, [backorder_id], context=context)

            if picking.picking_type_code=='outgoing' and picking.internal_number == '/' and ('return' not in picking.name  and  'retour' not in picking.name):
                sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.out.number')
                self.write(cr, uid, [picking.id], {'name':sequence,
                                                    'internal_number':picking.name}, context=context)
                self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })

            if picking.picking_type_code=='outgoing' and picking.internal_number == '/' and ('return' in picking.name  or 'retour' in picking.name):
                 sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.out.return.number')
                 self.write(cr, uid, [picking.id], {'name':sequence,
                                                     'internal_number':picking.name}, context=context)
                 self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })

            if picking.picking_type_code=='incoming' and picking.internal_number == '/' and ('return' not in picking.name  and  'retour' not in picking.name):
                 sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.in.number')
                 self.write(cr, uid, [picking.id], {'name':sequence,
                                                     'internal_number':picking.name}, context=context)
                 self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })

            if picking.picking_type_code=='incoming' and picking.internal_number == '/' and ('return' in picking.name  and  'retour' in picking.name):
                 sequence= self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.in.return.number')
                 self.write(cr, uid, [picking.id], {'name':sequence,
                                                     'internal_number':picking.name}, context=context)
                 self.write(cr, uid, [backorder_id], {'name':'Instance'+sequence })
            return backorder_id
        return False

    def _prepare_values_extra_move(self, cr, uid, op, product, remaining_qty, context=None):
        """
        Creates an extra move when there is no corresponding original move to be copied
        """
        uom_obj = self.pool.get("product.uom")
        uom_id = product.uom_id.id
        qty = remaining_qty
        procurement_id=False
        picking_type_id=False
        if op.product_id and op.product_uom_id and op.product_uom_id.id != product.uom_id.id:
            if op.product_uom_id.factor > product.uom_id.factor: #If the pack operation's is a smaller unit
                uom_id = op.product_uom_id.id
                #HALF-UP rounding as only rounding errors will be because of propagation of error from default UoM
                qty = uom_obj._compute_qty_obj(cr, uid, product.uom_id, remaining_qty, op.product_uom_id, rounding_method='HALF-UP')
        op_link_ids=self.pool.get('stock.move.operation.link').search(cr,uid,[('operation_id','=',op.id)])
        for op_link in self.pool.get('stock.move.operation.link').browse(cr,uid,op_link_ids,context):
            move=op_link.move_id
            procurement_id=move.procurement_id.id
            picking_type_id=move.picking_type_id.id

        picking = op.picking_id
        res = {
            'picking_id': picking.id,
            'location_id': picking.location_id.id,
            'location_dest_id': picking.location_dest_id.id,
            'product_id': product.id,
            'product_uom': uom_id,
            'product_uom_qty': qty,
            'procurement_id':procurement_id,
            'invoice_state':picking.invoice_state,
            'picking_type_id':picking_type_id,
            'name': _('Extra Move: ') + product.name,
            'state': 'draft',
            }
        return res

    # @api.multi
    # def control_quatitative_validation(self):
    #     self.flag_control=True

    @api.cr_uid_ids_context
    def do_enter_transfer_details(self, cr, uid, picking, context=None):
        if not context:
            context = {}
        else:
            context = context.copy()
        context.update({
            'active_model': self._name,
            'active_ids': picking,
            'active_id': len(picking) and picking[0] or False
        })
        for picking_id in self.browse(cr, uid, picking, context=context):
            if not self.pool.get('res.users').has_group(cr, uid,
                                                        'stock_cmc.group_stock_transfer_bl') and picking_id.picking_type_code == 'outgoing':
                raise exceptions.ValidationError(_(
                    'Only user with this access: rights do transfer BL are allowed to do bl transfer'))
            else :
                if picking_id.picking_type_code == 'outgoing' and not picking_id.type_declaration:
                    raise osv.except_osv(_('Error!'), _("No type declaration declared."))
                if picking_id.picking_type_code=='incoming' and picking_id.internal_number == '/' and ('return' in picking_id.name  or  'retour' in picking_id.name) and not picking_id.type_declaration:
                    raise osv.except_osv(_('Error!'), _("No type declaration declared."))

        created_id = self.pool['stock.transfer_details'].create(cr, uid,
                                                                {'picking_id': len(picking) and picking[0] or False},
                                                                context)
        return self.pool['stock.transfer_details'].wizard_view(cr, uid, created_id, context)

    @api.cr_uid_ids_context
    def do_transfer(self, cr, uid, picking_ids, context=None):
        """
            If no pack operation, we do simple action_done of the picking
            Otherwise, do the pack operations
        """
        if not context:
            context = {}
        notrack_context = dict(context, mail_notrack=True)
        stock_move_obj = self.pool.get('stock.move')
        for picking in self.browse(cr, uid, picking_ids, context=context):
            # if picking.flag_control ==False:
            #     raise osv.except_osv(_('Error'), _('control quantitative not validated!'))
            if picking.picking_type_code == 'outgoing':
                parameter_obj = self.pool.get('ir.config_parameter')
                param_required_customs_stock_picking_number = parameter_obj.get_param(cr, uid, 'required_customs_stock_picking_number')
                if param_required_customs_stock_picking_number == "True" and not picking.customs_number:
                    raise osv.except_osv(_('Warning!'), _("Customs number is required."))

            picking_state= picking.state
            if not picking.pack_operation_ids:
                self.action_done(cr, uid, [picking.id], context=context)
                continue
            else:
                need_rereserve, all_op_processed = self.picking_recompute_remaining_quantities(cr, uid, picking, context=context)
                #create extra moves in the picking (unexpected product moves coming from pack operations)
                todo_move_ids = []
                if not all_op_processed:
                    todo_move_ids += self._create_extra_moves(cr, uid, picking, context=context)

                #split move lines if needed
                toassign_move_ids = []
                for move in picking.move_lines:
                    # test price unit = 0
                    if move.price == 0 and picking.picking_type_code=='outgoing' and ('return' not in picking.name  and  'retour' not in picking.name):
                        raise except_orm(_('Alert'), _(
                            'Cant do transfer \n'
                            'price unit for this product: %s equal 0') %(move.name))

                    remaining_qty = move.remaining_qty
                    if move.state in ('done', 'cancel'):
                        #ignore stock moves cancelled or already done
                        continue
                    elif move.state == 'draft':
                        toassign_move_ids.append(move.id)
                    if float_compare(remaining_qty, 0,  precision_rounding = move.product_id.uom_id.rounding) == 0:
                        if move.state in ('draft', 'assigned', 'confirmed'):
                            todo_move_ids.append(move.id)
                    elif float_compare(remaining_qty,0, precision_rounding = move.product_id.uom_id.rounding) > 0 and \
                                float_compare(remaining_qty, move.product_qty, precision_rounding = move.product_id.uom_id.rounding) < 0:
                        new_move = stock_move_obj.split(cr, uid, move, remaining_qty, context=notrack_context)
                        todo_move_ids.append(move.id)
                        #Assign move as it was assigned before
                        toassign_move_ids.append(new_move)
                if need_rereserve or not all_op_processed:
                    if not picking.location_id.usage in ("supplier", "production", "inventory"):
                        self.rereserve_quants(cr, uid, picking, move_ids=todo_move_ids, context=context)
                    self.do_recompute_remaining_quantities(cr, uid, [picking.id], context=context)
                if todo_move_ids and not context.get('do_only_split'):
                    if picking_state!='assigned':
                        operations_before_done = self.pool.get('stock.move').get_operations_as_action_done(cr, uid, todo_move_ids, context=context)
                        for operation in operations_before_done:
                            self.pool.get('stock.move').check_before_action_done(cr, uid, operation, context=context)
                    self.pool.get('stock.move').action_done(cr, uid, todo_move_ids, context=notrack_context)
                elif context.get('do_only_split'):
                    context = dict(context, split=todo_move_ids)
            back_order_id = self._create_backorder(cr, uid, picking, context=context)

            if toassign_move_ids:
                stock_move_obj.action_assign(cr, uid, toassign_move_ids, context=context)

            if back_order_id:
                self.do_unreserve(cr, uid, [back_order_id], context=context)
            parameter_obj = self.pool.get('ir.config_parameter')
            param_envoie_accuse = parameter_obj.get_param(cr, uid, 'envoi_accuse_bl')
            if param_envoie_accuse =="True":
                if picking.picking_type_code=='outgoing' and ('return' not in picking.internal_number  and  'retour' not in picking.internal_number):
                    em='False'
                    if picking.partner_id.email_purchase:
                        em=[picking.partner_id.email_purchase]
                    elif picking.partner_id.email:
                        em=[picking.partner_id.email]
                    # test email of partner
                    if em=='False':
                        raise Warning(_("adress email for partner %s is missing") % (picking.partner_id.name))
                    if em !='False':
                        salesman_emails=[]
                        for move in picking.move_lines:
                            usr_rel= self.pool.get('partner.categ.rel').search(cr,uid,[('partner_id','=',picking.partner_id.id),('categ_id','=',move.product_id.classe.id)])
                            if usr_rel:
                                salesman_id=self.pool.get('partner.categ.rel').browse(cr,uid,usr_rel[0])
                                salesman_name = salesman_id.salesman_id.name
                                # test email of salesman
                                if not salesman_id.salesman_id.email:
                                    raise Warning(_("adress email for salesman is ' %s ' missing") % (salesman_name))

                                salesman_emails.append(salesman_id.salesman_id.email)
                        #send email to partner and salesmen to infororm them of the picking
                        ir_actions_report = self.pool.get('ir.actions.report.xml')
                        report_ids = ir_actions_report.search(cr, uid,[('report_name', '=', 'stock.bl.receipt')])
                        report=ir_actions_report.browse(cr,uid,report_ids[0])
                        data, format = openerp.report.render_report(cr, uid, [picking.id], report.report_name, {},{'lang': 'fr_FR'})
                        file_name = _("Accuse_BL_" + picking.name+ ".pdf")
                        #send mail for the salesmen
                        ir_mail_server = self.pool.get('ir.mail_server')
                        message=_("You find your sale order receipt in attachment")
                        user=self.pool.get('res.users').browse(cr,uid,[uid])
                        msg = ir_mail_server.build_email(user.partner_id.email, em, _("Sale order receipt for BL n:  ")+picking.name, message,salesman_emails,None,False,[(file_name,data)])
                        try:
                            ir_mail_server.send_email(cr,uid,msg)
                        except:
                            cr.commit()
                            picking.refresh()
                            raise except_orm(_('Warning'), _(
                                'Cant send the sale order receipt'))

        return True

    @api.cr_uid_ids_context
    def do_prepare_partial(self, cr, uid, picking_ids, context=None):
        context = context or {}
        pack_operation_obj = self.pool.get('stock.pack.operation')
        # used to avoid recomputing the remaining quantities at each new pack operation created
        ctx = context.copy()
        ctx['no_recompute'] = True

        # get list of existing operations and delete them
        existing_package_ids = pack_operation_obj.search(cr, uid, [('picking_id', 'in', picking_ids)], context=context)
        if existing_package_ids:
            pack_operation_obj.unlink(cr, uid, existing_package_ids, context)
        for picking in self.browse(cr, uid, picking_ids, context=context):
            forced_qties = {}  # Quantity remaining after calculating reserved quants
            picking_quants = []
            # Calculate packages, reserved quants, qtys of this picking's moves
            for move in picking.move_lines.sorted(key=lambda r: r.create_date).filtered(lambda r: r.state != 'cancel'):
                if move.state not in ('assigned', 'confirmed', 'waiting'):
                    continue
                move_quants = move.reserved_quant_ids
                picking_quants += move_quants
                forced_qty = (move.state == 'assigned') and move.product_qty - sum([x.qty for x in move_quants]) or 0
                # if we used force_assign() on the move, or if the move is incoming, forced_qty > 0
                if float_compare(forced_qty, 0, precision_rounding=move.product_id.uom_id.rounding) > 0:
                    if forced_qties.get(move.product_id):
                        forced_qties[move.product_id] += forced_qty
                    else:
                        forced_qties[move.product_id] = forced_qty
            for vals in self._prepare_pack_ops(cr, uid, picking, picking_quants, forced_qties, context=context):
                pack_operation_obj.create(cr, uid, vals, context=ctx)
        # recompute the remaining quantities all at once
        self.do_recompute_remaining_quantities(cr, uid, picking_ids, context=context)
        self.write(cr, uid, picking_ids, {'recompute_pack_op': False}, context=context)

    @api.cr_uid_ids_context
    def do_unreserve(self, cr, uid, picking_ids, context=None):
        """
          Will remove all quants for picking in picking_ids
        """
        moves_to_unreserve = []
        pack_line_to_unreserve = []
        for picking in self.browse(cr, uid, picking_ids, context=context):
            moves_to_unreserve += [m.id for m in picking.move_lines if m.state not in ('done', 'cancel')]
            pack_line_to_unreserve += [p.id for p in picking.pack_operation_ids]
        if moves_to_unreserve:
            if pack_line_to_unreserve:
                self.pool.get('stock.pack.operation').unlink(cr, uid, pack_line_to_unreserve, context=context)
            self.pool.get('stock.move').do_unreserve(cr, uid, moves_to_unreserve, context=context)
            for m in picking.move_lines:
                m.product_confirmed_qty= 0

class stock_move(models.Model):
    _inherit = "stock.move"
    _name = "stock.move"


    @api.one
    @api.depends('product_id')
    def _cheak_code_barre(self):
        if self.product_id.baracode_cmc:
            self.code_barre= True
        else:
            self.code_barre=  False

    @api.one
    @api.depends('procurement_id','purchase_line_id','invoice_line_id')
    def _get_unit_price(self):
        if self.picking_type_id.code == 'outgoing':
            self.price=self.procurement_id.sale_line_id.price_unit
        elif self.picking_type_id.code == 'incoming':
            if self.invoice_line_id:
                self.price=self.invoice_line_id.price_unit
            elif self.purchase_line_id:
                self.price=self.purchase_line_id.price_unit
        else:
            self.price=0.0

    @api.one
    @api.depends('procurement_id','purchase_line_id','invoice_line_id')
    def _get_discount(self):
        if self.picking_type_id.code=='outgoing':
            self.discount=self.procurement_id.sale_line_id.discount
        elif self.picking_type_id.code=='incoming':
            if self.invoice_line_id:
                self.discount=self.invoice_line_id.discount
            elif self.purchase_line_id:
                self.discount=self.purchase_line_id.discount
        else:
            self.discount=0.0

    @api.one
    @api.depends('state', 'picking_id.state')
    def _get_qty_stock_after_move(self):
        self.qty_stock_after_move = self.product_id.qty_available





    #columns
    invoice_line_id = fields.Many2one('account.invoice.line', string='Invoice Ligne')
    code_barre = fields.Boolean(compute='_cheak_code_barre', readonly=True, string="Barcode", store=False)
    loc_rack =  fields.Char(related='product_id.loc_rack',  string='Rack',store=True)
    partner = fields.Many2one(related='picking_id.partner_id', string='Partner',store=False)
    price = fields.Float(compute='_get_unit_price', digits= dp.get_precision('Product Price'), readonly=True, string="Price unitaire",)
    price_currency_id = fields.Many2one('res.currency', string='Currency for average price', help="Technical field used to record the currency chosen by the user during a picking confirmation (when average price costing method is used)")
    discount = fields.Float(compute='_get_discount', digits= dp.get_precision('Discount'), readonly=True, string="Discount (%)",)
    categ_id = fields.Many2one(related='product_id.categ_id',  string='Category', store=False)
    classe = fields.Many2one(related='product_id.classe',  string='Classe', store=False)
    invoice_id = fields.Many2one(related='invoice_line_id.invoice_id',  string='Invoice', store=False)
    nbr_error = fields.Integer("Nombre d'erreur", default=0, copy=False,)
    picking_type_code =  fields.Selection(related='picking_type_id.code',  string='Type',store=False)
    product_weight = fields.Float('product_weight', default=0.0,  digits=dp.get_precision('Product Unit of Measure'),)
    qty_stock_after_move = fields.Float(compute='_get_qty_stock_after_move',default=None ,string='qty stock after move', store=True)


     #maj du prix de revient
    @api.cr_uid_ids_context
    def product_price_update_before_done(self, cr, uid, ids, context=None):
        product_obj = self.pool.get('product.product')
        tmpl_dict = {}
        for move in self.browse(cr, uid, ids, context=context):
            #adapt standard price on incomming moves if the product cost_method is 'average'
            if (move.location_id.usage == 'supplier') and (move.product_id.cost_method == 'average') and (move.price_unit>0):
                product = move.product_id
                prod_tmpl_id = move.product_id.product_tmpl_id.id
                qty_available = move.product_id.product_tmpl_id.qty_available

                #cmc
                if move.invoice_line_id:
                    product_cost_price=move.invoice_line_id.prix_revient_unitaire
                else:
                    product_cost_price=move.price_unit


                if tmpl_dict.get(prod_tmpl_id):
                    product_avail = qty_available + tmpl_dict[prod_tmpl_id]
                else:
                    tmpl_dict[prod_tmpl_id] = 0
                    product_avail = qty_available
                if product_avail <= 0:
                    new_std_price = move.price_unit
                    new_cost_price= product_cost_price
                else:
                    # Get the standard price
                    amount_unit = product.standard_price
                    if amount_unit<=0:
                        new_std_price=move.price_unit
                    else:
                        new_std_price = ((amount_unit * product_avail) + (move.price_unit * move.product_qty)) / (product_avail + move.product_qty)

                    #cmc
                    amount_cost_unit = product.purchase_cost_price
                    if amount_cost_unit<=0:
                        new_cost_price=product_cost_price
                    else:
                        new_cost_price = ((amount_cost_unit * product_avail) + (product_cost_price * move.product_qty)) / (product_avail + move.product_qty)

                tmpl_dict[prod_tmpl_id] += move.product_qty
                # Write the standard price, as SUPERUSER_ID because a warehouse manager may not have the right to write on products
                product_obj.write(cr, SUPERUSER_ID, [product.id], {'standard_price': new_std_price}, context=context)

                #cmc
                product_obj.write(cr, SUPERUSER_ID, [product.id], {'purchase_cost_price': new_cost_price})


    #ajout 2iem sequence que ds la validation du bon on lui affect un num
    @api.cr_uid_ids_context
    def action_done(self, cr, uid, ids, context=None):
        """ Process completely the moves given as ids and if all moves are done, it will finish the picking.
        """
        self.product_price_update_before_done(cr, uid, ids, context=context)

        context = context or {}
        picking_obj = self.pool.get("stock.picking")
        quant_obj = self.pool.get("stock.quant")
        todo = [move.id for move in self.browse(cr, uid, ids, context=context) if move.state == "draft"]
        if todo:
            ids = self.action_confirm(cr, uid, todo, context=context)
        pickings = set()
        procurement_ids = []
        #Search operations that are linked to the moves
        operations = set()
        move_qty = {}
        for move in self.browse(cr, uid, ids, context=context):
            move_qty[move.id] = move.product_qty
            for link in move.linked_move_operation_ids:
                operations.add(link.operation_id)

        #Sort operations according to entire packages first, then package + lot, package only, lot only
        operations = list(operations)
        operations.sort(key=lambda x: ((x.package_id and not x.product_id) and -4 or 0) + (x.package_id and -2 or 0) + (x.lot_id and -1 or 0))

        for ops in operations:
            if ops.picking_id:
                pickings.add(ops.picking_id.id)
            main_domain = [('qty', '>', 0)]
            for record in ops.linked_move_operation_ids:
                move = record.move_id
                self.check_tracking(cr, uid, move, not ops.product_id and ops.package_id.id or ops.lot_id.id, context=context)
                prefered_domain = [('reservation_id', '=', move.id)]
                fallback_domain = [('reservation_id', '=', False)]
                fallback_domain2 = ['&', ('reservation_id', '!=', move.id), ('reservation_id', '!=', False)]
                prefered_domain_list = [prefered_domain] + [fallback_domain] + [fallback_domain2]
                dom = main_domain + self.pool.get('stock.move.operation.link').get_specific_domain(cr, uid, record, context=context)
                quants = quant_obj.quants_get_prefered_domain(cr, uid, ops.location_id, move.product_id, record.qty, domain=dom, prefered_domain_list=prefered_domain_list,
                                                          restrict_lot_id=move.restrict_lot_id.id, restrict_partner_id=move.restrict_partner_id.id, context=context)
                if ops.product_id:
                    #If a product is given, the result is always put immediately in the result package (if it is False, they are without package)
                    quant_dest_package_id  = ops.result_package_id.id
                    ctx = context
                else:
                    # When a pack is moved entirely, the quants should not be written anything for the destination package
                    quant_dest_package_id = False
                    ctx = context.copy()
                    ctx['entire_pack'] = True
                quant_obj.quants_move(cr, uid, quants, move, ops.location_dest_id, location_from=ops.location_id, lot_id=ops.lot_id.id, owner_id=ops.owner_id.id, src_package_id=ops.package_id.id, dest_package_id=quant_dest_package_id, context=ctx)

                # Handle pack in pack
                if not ops.product_id and ops.package_id and ops.result_package_id.id != ops.package_id.parent_id.id:
                    self.pool.get('stock.quant.package').write(cr, SUPERUSER_ID, [ops.package_id.id], {'parent_id': ops.result_package_id.id}, context=context)
                if not move_qty.get(move.id):
                    raise osv.except_osv(_("Error"), _("The roundings of your Unit of Measures %s on the move vs. %s on the product don't allow to do these operations or you are not transferring the picking at once. ") % (move.product_uom.name, move.product_id.uom_id.name))
                move_qty[move.id] -= record.qty
        #Check for remaining qtys and unreserve/check move_dest_id in
        move_dest_ids = set()
        for move in self.browse(cr, uid, ids, context=context):
            move_qty_cmp = float_compare(move_qty[move.id], 0, precision_rounding=move.product_id.uom_id.rounding)
            if move_qty_cmp > 0:  # (=In case no pack operations in picking)
                main_domain = [('qty', '>', 0)]
                prefered_domain = [('reservation_id', '=', move.id)]
                fallback_domain = [('reservation_id', '=', False)]
                fallback_domain2 = ['&', ('reservation_id', '!=', move.id), ('reservation_id', '!=', False)]
                prefered_domain_list = [prefered_domain] + [fallback_domain] + [fallback_domain2]
                self.check_tracking(cr, uid, move, move.restrict_lot_id.id, context=context)
                qty = move_qty[move.id]
                quants = quant_obj.quants_get_prefered_domain(cr, uid, move.location_id, move.product_id, qty, domain=main_domain, prefered_domain_list=prefered_domain_list, restrict_lot_id=move.restrict_lot_id.id, restrict_partner_id=move.restrict_partner_id.id, context=context)
                quant_obj.quants_move(cr, uid, quants, move, move.location_dest_id, lot_id=move.restrict_lot_id.id, owner_id=move.restrict_partner_id.id, context=context)

            # If the move has a destination, add it to the list to reserve
            if move.move_dest_id and move.move_dest_id.state in ('waiting', 'confirmed'):
                move_dest_ids.add(move.move_dest_id.id)

            if move.procurement_id:
                if(move.procurement_id.id not in procurement_ids):
                    procurement_ids.append(move.procurement_id.id)

            # unreserve the quants and make them available for other operations/moves
            quant_obj.quants_unreserve(cr, uid, move, context=context)
        # Check the packages have been placed in the correct locations
        self._check_package_from_moves(cr, uid, ids, context=context)
        # set the move as done
        self.write(cr, uid, ids, {'state': 'done', 'date': time.strftime(DEFAULT_SERVER_DATETIME_FORMAT)}, context=context)
        self.pool.get('procurement.order').check(cr, uid, procurement_ids, context=context)
        # assign destination moves
        if move_dest_ids:
            self.action_assign(cr, uid, list(move_dest_ids), context=context)
        # check picking state to set the date_done is needed
        done_picking = []
        for picking in picking_obj.browse(cr, uid, list(pickings), context=context):
            if picking.state == 'done' and not picking.date_done:
                done_picking.append(picking.id)
                if picking.picking_type_code=='outgoing' and picking.internal_number == '/' and ('return' not in picking.name  and  'retour' not in picking.name):
                    picking_obj.write(cr, uid, [picking.id], {'name':self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.out.number'),
                                                    'internal_number':picking.name}, context=context)
                if picking.picking_type_code=='outgoing' and picking.internal_number == '/' and ('return' in picking.name or 'retour' in picking.name):
                    picking_obj.write(cr, uid, [picking.id], {'name':self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.out.return.number'),
                                                     'internal_number':picking.name}, context=context)
                if picking.picking_type_code=='incoming' and picking.internal_number == '/' and ('return' not in picking.name  and  'retour' not in picking.name):
                    picking_obj.write(cr, uid, [picking.id], {'name':self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.in.number'),
                                                     'internal_number':picking.name}, context=context)
                if picking.picking_type_code=='incoming' and picking.internal_number == '/' and ('return' in picking.name or 'retour' in picking.name):
                    picking_obj.write(cr, uid, [picking.id], {'name':self.pool.get('ir.sequence').get(cr, uid, 'stock.picking.in.return.number'),
                                                     'internal_number':picking.name}, context=context)
        if done_picking:
            picking_obj.write(cr, uid, done_picking, {'date_done': time.strftime(DEFAULT_SERVER_DATETIME_FORMAT)}, context=context)

        return True


    def get_operations_as_action_done(self, cr, uid, ids, context=None):
        """Get stock.pack.operation from stock move Copied from 'action_done' original method

        I don't know if use directly move.linked_move_operation_ids or move.pack_operation_ids is a good idea.
        But I prefer use native extract data.  Move don't exists 'lot_id', then this is necessary to get it  """

        # Search operations that are linked to the moves
        operations = set()
        for move in self.browse(cr, uid, ids, context=context):
            for link in move.linked_move_operation_ids:
                operations.add(link.operation_id)

        # Sort operations according to entire packages first,
        # then package + lot, package only, lot only
        operations = list(operations)
        # This part not is necessary
        # operations.sort(key=lambda x: (
        #    (x.package_id and not x.product_id) and -4 or 0) \
        #    + (x.package_id and -2 or 0) + (x.lot_id and -1 or 0))
        return operations


    def check_before_done_no_negative( self, cr, uid, product_id, product_uom, product_qty,location_id, lot_id=None, context=None):
        """
        Check quantity no negative from a location.
        if product has active check_no_negative and location is internal Use lot_id if exists to get quantity available
        @param self: The object pointer.
        @param cr: A database cursor
        @param uid: ID of the user currently logged in
        @param product_id: integer with product.product to check
        @param location_id: integer with stock.location to check
        @param lot_id: optional integer with stock.production.lot to check
        @param context: A standard dictionary
        @return: True if quantity available >= 0 triggers an exception if quantity available <0
        """
        product_pool = self.pool.get('product.product')
        location_pool = self.pool.get('stock.location')
        lot_pool = self.pool.get('stock.production.lot')
        product_uom_obj = self.pool.get('product.uom')
        product_data = product_pool.read(
            cr, uid,
            [product_id], ['name', 'uom_id' , 'default_code'],
            context=context)[0]
        location_data = location_pool.read(
            cr, uid, [location_id],
            ['complete_name', 'usage'],
            context=context)[0]
        if location_data['usage'] == 'internal':
            ctx = context.copy()
            ctx.update({
                'lot_id': lot_id,
                'location': location_id,
                'compute_child': True,
            })
            qty_available_before_done = product_pool.read(
                cr, uid,
                [product_id], ['qty_available'],
                context=ctx)[0]['qty_available']
            default_uom_id = product_data['uom_id'][0]
            qty_computed = product_uom_obj._compute_qty(
                cr, uid, product_uom, product_qty, default_uom_id)
            qty_available_after_done = \
                qty_available_before_done - qty_computed
            if qty_available_after_done < 0:
                lot_msg_str = ""
                if lot_id:
                    lot_data = lot_pool.read(
                        cr, uid,
                        [lot_id], ['name'],
                        context=context)[0]
                    lot_msg_str = _(
                        " with the lot/serial '%s' "
                    ) % lot_data['name']
                raise exceptions.ValidationError(_(
                    "Product '[%s] %s' with negative stock \n "
                    "with this move "
                    "you will have a quantity of "
                    "'%s' \n%sin location \n'%s'"
                ) % (product_data['default_code'], product_data['name'],
                     qty_available_after_done,
                     lot_msg_str,
                     location_data['complete_name'],))

        return True



class stock_return_picking(models.TransientModel):
    _inherit = 'stock.return.picking'

    def _create_returns(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        record_id = context and context.get('active_id', False) or False
        move_obj = self.pool.get('stock.move')
        pick_obj = self.pool.get('stock.picking')
        uom_obj = self.pool.get('product.uom')
        data_obj = self.pool.get('stock.return.picking.line')
        pick = pick_obj.browse(cr, uid, record_id, context=context)
        data = self.read(cr, uid, ids[0], context=context)
        returned_lines = 0

        # Cancel assignment of existing chained assigned moves
        moves_to_unreserve = []
        for move in pick.move_lines:
            to_check_moves = [move.move_dest_id] if move.move_dest_id.id else []
            while to_check_moves:
                current_move = to_check_moves.pop()
                if current_move.state not in ('done', 'cancel') and current_move.reserved_quant_ids:
                    moves_to_unreserve.append(current_move.id)
                split_move_ids = move_obj.search(cr, uid, [('split_from', '=', current_move.id)], context=context)
                if split_move_ids:
                    to_check_moves += move_obj.browse(cr, uid, split_move_ids, context=context)

        if moves_to_unreserve:
            move_obj.do_unreserve(cr, uid, moves_to_unreserve, context=context)
            #break the link between moves in order to be able to fix them later if needed
            move_obj.write(cr, uid, moves_to_unreserve, {'move_orig_ids': False}, context=context)

        #Create new picking for returned products
        pick_type_id = pick.picking_type_id.return_picking_type_id and pick.picking_type_id.return_picking_type_id.id or pick.picking_type_id.id
        sequence_id = self.pool.get('stock.picking.type').browse(cr, uid, pick_type_id, context=context).sequence_id.id
        new_pick_name=self.pool.get('ir.sequence').get_id(cr, uid, sequence_id, 'id', context=context)
        new_picking = pick_obj.copy(cr, uid, pick.id, {
            'name': _('%s-%s-return') % (new_pick_name, pick.name),
            'move_lines': [],
            'picking_type_id': pick_type_id,
            'state': 'draft',
            'origin': pick.name,
            'invoice_id':False,
            'type_declaration':False,
            'nb_colis_calculated':False,
            'poids_brut_calculated':False
        }, context=context)

        for data_get in data_obj.browse(cr, uid, data['product_return_moves'], context=context):
            move = data_get.move_id
            if not move:
                raise osv.except_osv(_('Warning !'), _("You have manually created product lines, please delete them to proceed"))
            new_qty = data_get.quantity

            if new_qty <= move.product_qty:
                # The return of a return should be linked with the original's destination move if it was not cancelled
                if move.origin_returned_move_id.move_dest_id.id and move.origin_returned_move_id.move_dest_id.state != 'cancel':
                    move_dest_id = move.origin_returned_move_id.move_dest_id.id
                else:
                    move_dest_id = False

                returned_lines += 1
                move_obj.copy(cr, uid, move.id, {
                    'product_id': data_get.product_id.id,
                    'product_uom_qty': new_qty,
                    'product_uos_qty': new_qty * move.product_uos_qty / move.product_uom_qty,
                    'picking_id': new_picking,
                    'state': 'draft',
                    'location_id': move.location_dest_id.id,
                    'location_dest_id': move.location_id.id,
                    'origin_returned_move_id': move.id,
                    'procure_method': 'make_to_stock',
                    'restrict_lot_id': data_get.lot_id.id,
                    'move_dest_id': move_dest_id,
                })
            else:
                raise  osv.except_osv(
                    _('Error!'),
                    _("new qty > move line qty"))
        if data['invoice_state'] == '2binvoiced':
            move_ids = [x.id for x in pick_obj.browse(cr, uid, new_picking, context=context).move_lines]
            move_obj.write(cr, uid, move_ids, {'invoice_state': '2binvoiced'})
        else:
            move_ids = [x.id for x in pick_obj.browse(cr, uid, new_picking, context=context).move_lines]
            move_obj.write(cr, uid, move_ids, {'invoice_state': 'none'})

        if not returned_lines:
            raise osv.except_osv(_('Warning!'), _("Please specify at least one non-zero quantity."))

        pick_obj.action_confirm(cr, uid, [new_picking], context=context)
        pick_obj.action_assign(cr, uid, [new_picking], context)



        return new_picking, pick_type_id


class procurement_order(osv.osv):
    _inherit = "procurement.order"

    def run(self, cr, uid, ids, autocommit=False, context=None):
        new_ids = [x.id for x in self.browse(cr, uid, ids, context=context) if x.state not in ('running', 'done', 'cancel')]
        res = super(procurement_order, self).run(cr, uid, new_ids, autocommit=autocommit, context=context)
        move_to_confirm_ids = []
        for procurement in self.browse(cr, uid, new_ids, context=context):
            if procurement.state == "running" and procurement.rule_id and procurement.rule_id.action == "move":
                move_to_confirm_ids += [m.id for m in procurement.move_ids]
                self.pool.get('stock.move').write(cr, uid, move_to_confirm_ids, {'state': 'draft'}, context=context)

        return res

