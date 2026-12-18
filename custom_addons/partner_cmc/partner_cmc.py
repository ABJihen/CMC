# -*- coding: utf-8 -*-

from openerp import models, fields, api, _

class res_partner(models.Model):
    _inherit = "res.partner"     

    @api.multi
    @api.depends('country_id', 'company_id')
    def isForeign(self):
        if self.country_id.id != self.company_id.country_id.id :
            return True
        else:
            return False


    @api.one  
    #@api.depends('category_id')
    def _etiquette_partner(self):
        chaine=''
        parameter_obj = self.env['ir.config_parameter']
        tag_id = parameter_obj.get_param('id.etiquette.client')    
        if self.category_id:               
            for categ in self.category_id:
                if categ.parent_id.name == tag_id: 
                    chaine=chaine+categ.name               
        self.etiquette= chaine     
        
    @api.one  
    @api.depends('name','etiquette')
    def _name_etiquette_partner(self):
        self.name_etiquette=self.name+self.etiquette


    @api.one
    def _get_warranty_check(self):
        total=0
        warrenty_check = self.env['warranty.check'].search([('partner_id','=',self.id),('state','=','validated')])
        for warranty in warrenty_check:
            total=total+warranty.cc_check_amount
        self.warranty_check=total

    @api.one
    def _get_total_covert(self):
        total=self.warranty_check+self.insurance_credit_limit
        self.total_covert=total

    customs_code = fields.Char(string='Customs code',copy=False, size=60, track_visibility='onchange')
    tax_number = fields.Char(string='Tax Number', size=60, copy=False, track_visibility='onchange')
    commercial_register = fields.Char(string='Commercial register', copy=False, size=60, track_visibility='onchange')  
    resident = fields.Selection([('R', 'Resident'),('N', 'Non Resident')], string='Resident', select=True)
    insured = fields.Selection([('O', 'Assure'),('N', 'Non assure'), ('S', 'Suspendu'), ('R', 'Refus')],string='Status', select=True)
    autorisation = fields.Char(string='Autorisation', size=60, track_visibility='onchange')
    date_debut = fields.Date(string='Date debut', track_visibility='onchange')
    date_fin = fields.Date(string='Date fin', track_visibility='onchange')
    code = fields.Char(related='state_id.code',string='RG',readonly=True, copy=False)
    create_date = fields.Datetime(string='Create Date', readonly=True)
    nbr = fields.Integer(string='Number of Employees', help='Number of Employees in the company.')
    etiquette = fields.Char(compute='_etiquette_partner', string='tag partner', store=False,readonly=True,)
    name_etiquette = fields.Char(compute='_name_etiquette_partner', string='name partner', store=False,readonly=True,)
    blocked = fields.Boolean(String='Blocked')
    motif = fields.Char(String='Motif')
    partnership_agreement = fields.Boolean(String='Partnership Agreement')
    nbr_machine = fields.Integer(string='Number of Machine', help='Number of Machine in the company.')
    charge_of_recovery = fields.Many2one('res.users', string='Charge of recovery')
    production_regime = fields.Selection([('subcontracting', 'Subcontracting'),('contracting', 'Contracting'), ('final_product', 'Final Product')],string='Production regime', select=True)
    activity_segment = fields.Selection([('1', 'MAILLE'),('2', 'VETTEMENT TRAVAIL'),('3', 'LINGERIE'),
                                        ('4', 'CHEMISE '),('5', 'JEANS'),('6', 'PIECE A MANCHE'),
                                        ('7', 'BUREAU D’ETUDE'),('8', 'PLATFORME'),('9', 'AUTRE'),

                                        ], string='Activity segment', select=True)

    phone2 = fields.Char('Phone 2')
    email_purchase = fields.Char('Email purchase')
    capital = fields.Float('Capital')
    warranty_check = fields.Float(string='Warranty check', compute='_get_warranty_check')
    total_covert = fields.Float(string='Total couvert', compute='_get_total_covert')
    group_id = fields.Many2one('res.partner', 'Group')
    bl_price = fields.Boolean(String='Bl with price')
    show_price_inv_currency =  fields.Boolean(String='Show price in invoice currency')
    #eur_digit =  fields.Boolean(String='Show EUR with 3 digits')
    classification = fields.Selection([('c0', 'C0'), ('c1', 'C1'), ('c2', 'C2'), ('c3', 'C3'), ('c4', 'C4'), ('c5', 'C5')], string='Classification', select=True)
    nbr_orders_year = fields.Integer(string='Number of orders / year')
    disable_bloc_purchase = fields.Boolean(String='Eliminer blocage achat sur stock')
    belong_group = fields.Boolean(String='Belong to group', default=False)

    def name_get(self, cr, uid, ids,context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        res = []

        def _name_get(d):
            name = d.get('name','')
            category_id = d.get('category_id',False)
            if category_id:
                name = '%s %s' % (name,category_id)
            return (d['id'], name)
        for record in self.browse(cr, uid, ids, context=context):
            name = record.name
            partner_show_name_only = context.get('partner_show_name_only') if context.get('partner_show_name_only') else False
            if partner_show_name_only == True:
                res.append((record.id, name))
            else:
                if record.parent_id and not record.is_company:
                    name = "%s, %s" % (record.parent_id.name, name)
                if context.get('show_address'):
                    name = name + "\n" + self._display_address(cr, uid, record, without_company=True, context=context)
                    name = name.replace('\n\n','\n')
                    name = name.replace('\n\n','\n')
                if context.get('show_e<field name="commercial_register" /> mail') and record.email:
                    name = "%s <%s>" % (name, record.email)

                if record.category_id:
                    parameter_obj = self.pool.get('ir.config_parameter')
                    tag_id = parameter_obj.get_param(cr, uid, 'id.etiquette.client', default=None, context=None)
                    chaine=''
                    for categ in record.category_id:
                        if categ.parent_id.name == tag_id :
                            chaine=chaine+categ.name
                    mydict = {
                            'id': record.id,
                            'name': record.name,
                            'category_id': chaine,
                                  }
                    res.append(_name_get(mydict))
                else:
                    res.append((record.id, name))
        return res

    @api.one
    @api.constrains('name')
    def _check_unique_name(self):
        customer_exist=self.search([('name','=',self.name)])
        customer_exist_lower=self.search([('name','=',self.name.lower())])
        if len(customer_exist)>1  or len(customer_exist_lower)>1:           
            raise ValueError(_("The name of the partner must be unique !"))
        
    @api.one
    @api.constrains('customs_code')
    def _check_unique_customs_code(self):
        if self.customs_code:
            customer_exist=self.search([('customs_code','=',self.customs_code)])
            customer_exist_lower=self.search([('customs_code','=',self.customs_code.lower())])
            if len(customer_exist)>1  or len(customer_exist_lower)>1:           
                raise ValueError(_("The customs_code of the partner must be unique !"))

    @api.multi
    def _get_compte_customer(self, data):
        res=0
        if (data['date_account']):
            sql = """select sum(COALESCE((debit),0) - COALESCE((credit),0))
                               from account_move_line  l
                               where  l.partner_id = %s and l.account_id=%s and l.date<= %s """
            self._cr.execute(sql, (self.id, self.property_account_receivable.id,data['date_account']))
            res = self._cr.fetchone()[0]
        return res

    @api.multi
    def _calc_solde(self, compte, date):

        res=0
        if date:
            sql = """select sum(COALESCE((l.debit),0) - COALESCE((l.credit),0))
                                   from account_move_line l, account_account a, account_move_reconcile amc
                                   where a.id = l.account_id and l.reconcile_id = amc.id and l.partner_id = %s and a.code =ANY(%s) and l.reconcile_id is not null and a.reconcile = True and amc.create_date >= %s and l.create_date<= %s"""
            self._cr.execute(sql, (self.id, compte,date,date))
            result1=self._cr.fetchone()
            t1=result1 and result1[0] or 0.0
            sql = """select sum(COALESCE((l.debit),0) - COALESCE((l.credit),0))
                                   from account_move_line l, account_account a
                                   where a.id = l.account_id and l.partner_id = %s and a.code =ANY(%s) and l.reconcile_id is null and a.reconcile = True and l.date<= %s"""
            self._cr.execute(sql, (self.id, compte,date))
            result2=self._cr.fetchone()
            t2=result2 and result2[0] or 0.0
            res=t1+t2
        return res

    @api.multi
    def _get_compte_cheque(self, data):
        parameter_obj = self.env['ir.config_parameter']
        compte = parameter_obj.get_param('id.compte.cheque')
        compte_eur = parameter_obj.get_param('id.compte.cheque.eur')
        cmpt=[]
        cmpt.append(compte)
        cmpt.append(compte_eur)
        res=self._calc_solde(cmpt,data['date_account'])
        return res

    @api.multi
    def _get_compte_cheque_impayed(self, data):
        parameter_obj = self.env['ir.config_parameter']
        compte = parameter_obj.get_param('id.compte.cheque.impayed')
        compte_eur = parameter_obj.get_param('id.compte.cheque.impayed.eur')
        cmpt=[]
        cmpt.append(compte)
        cmpt.append(compte_eur)
        res=self._calc_solde(cmpt,data['date_account'])
        return res

    @api.multi
    def _get_compte_traite(self, data):
        parameter_obj = self.env['ir.config_parameter']
        compte = parameter_obj.get_param('id.compte.traite')
        cmpt=[]
        cmpt.append(compte)
        res=self._calc_solde(cmpt,data['date_account'])
        return res


    @api.multi
    def _get_compte_traite_escompte(self, data):
        parameter_obj = self.env['ir.config_parameter']
        compte = parameter_obj.get_param('id.compte.traite.escompte')
        cmpt=[]
        cmpt.append(compte)
        res=self._calc_solde(cmpt,data['date_account'])
        return res

    @api.multi
    def _get_compte_traite_impayed(self, data):
        parameter_obj = self.env['ir.config_parameter']
        compte = parameter_obj.get_param('id.compte.traite.impayed')
        cmpt=[]
        cmpt.append(compte)
        res=self._calc_solde(cmpt,data['date_account'])
        return res

    @api.multi
    def _get_total_due(self, data):
        a1=self._get_compte_customer(data) if self._get_compte_customer( data) else 0
        a2=self._get_compte_cheque( data) if self._get_compte_cheque( data) else 0
        a3=self._get_compte_traite( data) if self._get_compte_traite( data) else 0
        a4=self._get_compte_traite_escompte( data) if self._get_compte_traite_escompte( data) else 0
        a5=self._get_compte_cheque_impayed( data) if self._get_compte_cheque_impayed( data) else 0
        a6=self._get_compte_traite_impayed( data) if self._get_compte_traite_impayed( data) else 0
        return a1+a2+a3+a4+a5+a6
