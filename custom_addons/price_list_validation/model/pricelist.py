from openerp import models, fields, api
from openerp.tools.translate import _
from openerp.exceptions import except_orm, Warning, RedirectWarning

error1="Error The empty line must have the biggest sequence!: "
error2="Error You must have a single empty line ! "
error3="Error on duplicate of category! "
error4="Error on overlap of category! "
error5="Error on overlap between product and  category! "
error6="Error on duplicate of product! "
error7="Error the currency of the price list must be the same of the company sale currency! "

class product_price_list_item(models.Model):
    _inherit = 'product.pricelist.item'
    
    
    @api.one
    @api.constrains('product_id','categ_id')
    def _check_sequence_empty_line(self):
        if not self.categ_id and not self.product_id:
            self.env.cr.execute('SELECT max(sequence) ' \
                'FROM product_pricelist_item ' \
                'WHERE price_version_id = %s AND id <> %s',(self.price_version_id.id,self.id))
            res = int(self.env.cr.fetchone()[0] or 0.0)
            if self.sequence <= res:
                raise ValueError(_(error1))
            
    @api.one
    @api.constrains('product_id','categ_id')
    def _check_duplicate_empty_ligne(self):
        item_lines_ids = self.search([('price_version_id','=',self.price_version_id.id),('product_id','=',False),('categ_id','=',False),])
        if len(item_lines_ids)>1:
            raise ValueError(_(error2))
        if len(item_lines_ids)==0:
            raise ValueError(_(error2))    
       
    @api.one
    @api.constrains('product_id')
    def _check_duplicate_product(self):
        if self.product_id:
            item_lines_ids = self.search([('price_version_id','=',self.price_version_id.id),('product_id','=',self.product_id.id),])
            if len(item_lines_ids)>1:
                raise ValueError(_(error6))  
            
    
    @api.one
    @api.constrains('categ_id')
    def _check_duplicate_categ(self):
        if self.categ_id:
            item_lines_ids = self.search([('price_version_id','=',self.price_version_id.id),('categ_id','=',self.categ_id.id),])
            if len(item_lines_ids)>1:
                raise ValueError(_(error3))
    
    @api.one
    @api.constrains('categ_id') 
    def _check_overlap_categ(self):
        if self.categ_id:
            categ_ids = self.search([('price_version_id','=',self.price_version_id.id),('categ_id','child_of',self.categ_id.id)])
            if categ_ids:
                for line in categ_ids:
                    if line.sequence >= self.sequence and line.id!=self.id:
                        raise ValueError(_(error4))
    @api.one
    @api.constrains('categ_id')
    def _check_overlap_categ_child(self):
        categs_ids_list={}
        test=True
        if self.categ_id:
            categ=self.categ_id
            while test:
                if categ.parent_id:
                    categs_ids_list[categ.parent_id.id]=categ.parent_id.id
                    categ=categ.parent_id
                else:
                    test=False
        categ_ids = self.search([('price_version_id','=',self.price_version_id.id),('categ_id','in',categs_ids_list.keys())])
        if categ_ids:
            for line in categ_ids:
                if line.sequence <= self.sequence and line.id!=self.id:
                    raise ValueError(_(error4))

    @api.one
    @api.constrains('product_id','categ_id')
    def _check_overlap_product_categ(self):
        if self.categ_id:
            item_ids = self.search([('price_version_id','=',self.price_version_id.id),('product_id.categ_id','child_of',self.categ_id.id)])
            for line in item_ids:
                if line.sequence >= self.sequence and line.id!=self.id:
                    raise ValueError(_(error5))

    @api.one
    @api.constrains('product_id','categ_id')
    def _check_overlap_product_categ_child(self):
        
        if self.product_id:
            categs_ids_list={}
            test=True
            if self.product_id.categ_id:
                categ=self.product_id.categ_id
                categs_ids_list[self.product_id.categ_id.id]=self.product_id.categ_id.id
                while test:
                    if categ.parent_id:
                        categs_ids_list[categ.parent_id.id]=categ.parent_id.id
                        categ=categ.parent_id
                    else:
                        test=False

            categ_ids = self.search([('price_version_id','=',self.price_version_id.id),('categ_id','in',categs_ids_list.keys())])
            if categ_ids:
                for line in categ_ids:
                    if line.sequence <= self.sequence and line.id!=self.id:
                        raise ValueError(_(error5))




class product_pricelist(models.Model):
    _inherit = 'product.pricelist'

    @api.one
    @api.constrains('product_id','categ_id')
    def _check_sequence_empty_line(self):
        for version in self.version_id:
            for item in version.items_id:
                if not item.categ_id and not item.product_id:
                    self.env.cr.execute('SELECT max(sequence) ' \
                        'FROM product_pricelist_item ' \
                        'WHERE price_version_id = %s AND id <> %s',(item.price_version_id.id,item.id))
                    res = int(self.env.cr.fetchone()[0] or 0.0)
                    if item.sequence <= res:
                        raise ValueError(_(error1))

    @api.one
    @api.constrains('product_id','categ_id')
    def _check_duplicate_empty_ligne(self):
        for version in self.version_id:
            for item in version.items_id:
                item_lines_ids = self.env['product.pricelist.item'].search([('price_version_id','=',item.price_version_id.id),('product_id','=',False),('categ_id','=',False),])
                if len(item_lines_ids)>1:
                    raise ValueError(_(error2))
                if item.categ_id or item.product_id:
                    if len(item_lines_ids)==0:
                        raise ValueError(_(error2))
    
    @api.one
    @api.constrains('product_id')
    def _check_duplicate_product(self):
        for version in self.version_id:
            for item in version.items_id:
                if item.product_id:
                    item_lines_ids = self.env['product.pricelist.item'].search([('price_version_id','=',item.price_version_id.id),('product_id','=',item.product_id.id),])
                    if len(item_lines_ids)>1:
                        raise ValueError(_(error6))
    
    @api.one
    @api.constrains('categ_id')
    def _check_duplicate_categ(self):
        for version in self.version_id:
            for item in version.items_id:
                if item.categ_id:
                    item_lines_ids = self.env['product.pricelist.item'].search([('price_version_id','=',item.price_version_id.id),('categ_id','=',item.categ_id.id),])
                    if len(item_lines_ids)>1:
                        raise ValueError(_(error3))



    @api.one
    @api.constrains('categ_id')
    def _check_overlap_categ(self):
        for version in self.version_id:
            for item in version.items_id:
                if item.categ_id:
                    categ_ids = self.env['product.pricelist.item'].search([('price_version_id','=',item.price_version_id.id),('categ_id','child_of',item.categ_id.id)])
                    if categ_ids:
                        for line in categ_ids:
                            if line.sequence >= item.sequence and line.id!=item.id:
                                raise ValueError(_(error4))
    @api.one
    @api.constrains('categ_id')
    def _check_overlap_categ_child(self):
        for version in self.version_id:
            for item in version.items_id:
                categs_ids_list={}
                test=True
                if item.categ_id:
                    categ=item.categ_id
                    while test:
                        if categ.parent_id:
                            categs_ids_list[categ.parent_id.id]=categ.parent_id.id
                            categ=categ.parent_id

                        else:
                            test=False

                categ_ids = self.env['product.pricelist.item'].search([('price_version_id','=',item.price_version_id.id),('categ_id','in',categs_ids_list.keys())])
                if categ_ids:
                    for line in categ_ids:
                        if line.sequence <= item.sequence and line.id!=item.id:
                            raise ValueError(_(error4))

    @api.one
    @api.constrains('product_id','categ_id')
    def _check_overlap_product_categ(self):
        for version in self.version_id:
            for item in version.items_id:
                if item.categ_id:
                    item_ids = self.env['product.pricelist.item'].search([('price_version_id','=',item.price_version_id.id),('product_id.categ_id','child_of',item.categ_id.id)])
                    for line in item_ids:
                        if line.sequence >= item.sequence and line.id!=item.id:
                            raise ValueError(_(error5))
    
    @api.one
    @api.constrains('product_id','categ_id')
    def _check_overlap_product_categ_child(self):
        for version in self.version_id:
            for item in version.items_id:
                if item.product_id:
                    categs_ids_list={}
                    test=True
                    if item.product_id.categ_id:
                        categ=item.product_id.categ_id
                        categs_ids_list[item.product_id.categ_id.id]=item.product_id.categ_id.id
                        while test:
                            if categ.parent_id:
                                categs_ids_list[categ.parent_id.id]=categ.parent_id.id
                                categ=categ.parent_id

                            else:
                                test=False

                    categ_ids = self.env['product.pricelist.item'].search([('price_version_id','=',item.price_version_id.id),('categ_id','in',categs_ids_list.keys())])
                    if categ_ids:
                        for line in categ_ids:
                            if line.sequence <= item.sequence and line.id!=item.id:
                                raise ValueError(_(error5))

    @api.one
    @api.constrains('currency_id')
    def _check_currency(self):
        
       cmpny_id = self.env['res.users']._get_company()
       for company in self.env['res.company'].browse(cmpny_id):
           if self.currency_id.id!=company.sale_price_currency_id.id:
               raise ValueError(_(error7))

    
    @api.one
    def action_validate(self):
        message=""
        test=0
        items=self.env['product.pricelist.item']
        test_empt=False
        
        #tes_currency=self._check_currency()
        cmpny_id = self.env['res.users']._get_company()
        for company in self.env['res.company'].browse(cmpny_id):
           if self.currency_id.id!=company.sale_price_currency_id.id:
               test=test+1
               test_empt=True
               message=message + _(error7) +'; \n'
        
        for version in self.version_id:
            for item in version.items_id:
                #Test sequence line autres produit doit avoir la sequence la plus hote
                if not item.categ_id and not item.product_id:
                    self.env.cr.execute('SELECT max(sequence) ' \
                    'FROM product_pricelist_item ' \
                    'WHERE price_version_id = %s AND id <> %s',(item.price_version_id.id,item.id))
                    res = int(self.env.cr.fetchone()[0] or 0.0)
                    if item.sequence <= res:
                        test=test+1
                        message=message + error1 +'; \n'
                
                #Test plusieur ligne vide
                item_lines_ids = items.search([('price_version_id','=',item.price_version_id.id),('product_id','=',False),('categ_id','=',False),])
                if len(item_lines_ids)>1 and not test_empt:
                    test=test+1
                    test_empt=True
                    message=message + error2 +'; \n'
                if len(item_lines_ids)==0 and not test_empt:
                    test=test+1
                    test_empt=True
                    message=message + error2 +'; \n' 
                

                #Test double ou chevauchement des categories
                if item.categ_id:
                    #Test double des categories
                    item_lines_ids = items.search([('price_version_id','=',item.price_version_id.id),('categ_id','=',item.categ_id.id),])
                    if len(item_lines_ids)>1:
                        test=test+1
                        message=message + error3 + '(' + item.categ_id.complete_name +'); \n'

                    #Test chevauchement des categories
                    categ_ids = items.search([('price_version_id','=',item.price_version_id.id),('categ_id','child_of',item.categ_id.id)])
                    if categ_ids:
                        for line in categ_ids:
                            if line.sequence >= item.sequence and line.id!=item.id:
                                test=test+1
                                message=message + error4 + '(' + line.categ_id.complete_name + ' , ' + item.categ_id.complete_name +'); \n'
                    #Test chevauchement entre les produits et les categories
                    item_ids = items.search([('price_version_id','=',item.price_version_id.id),('product_id.categ_id','child_of',item.categ_id.id)])
                    for line in item_ids:
                        if line.sequence >= item.sequence and line.id!=item.id:
                            test=test+1
                            message=message + error5 + '([' + line.product_id.default_code + ']  '+ line.product_id.name+', sequence:  ' + str(line.sequence )+ ' , ' + item.categ_id.complete_name + ' , sequence: ' + str(item.sequence) + '); \n'
                #Test double des produits
                if item.product_id:
                   item_lines_ids = items.search([('price_version_id','=',item.price_version_id.id),('product_id','=',item.product_id.id),])
                   if len(item_lines_ids)>1:
                       test=test+1
                       message=_(message) + error6 + '([' + item.product_id.default_code + ']  '+ item.product_id.name +'); \n'   

        if message=="":
            message=_('No error the price list is validated')
        else:
            message=_(' Error price list: ' )+str(test)+ _(' erros \n') + message
        raise except_orm(_(' '), _(message))
    
    
    @api.one
    def write(self, vals):
        groups = self.env.user.has_group('partner_cmc.group_belong_group')
        if not groups:
            partner = self.env['res.partner'].search([('property_product_pricelist', '=', self.id),('belong_group','=',True)])
            if partner:
                    raise Warning(_("cannot modify list price , you don't have permission: 'belong to group' "))

        return super(product_pricelist, self).write(vals)


