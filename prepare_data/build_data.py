def collect_medical(self):
    cates = []
    inspects = []
    count = 0
    for item in self.col.find():
        data = {}
        basic_info = item['basic_info']
        name = basic_info['name']
        if not name:
            continue
        # 基本信息
        data['名称'] = name
        data['简介'] = '\n'.join(basic_info['desc']).replace('\r\n\t', '').replace('\r\n\n\n','').replace(' ','').replace('\r\n','\n')
        category = basic_info['category']
        data['所属类别'] = category
        cates += category
        inspect = item['inspect_info']
        inspects += inspect
        attributes = basic_info['attributes']
        # 成因及预防
        data['预防措施'] = item['prevent_info']
        data['成因'] = item['cause_info']
        # 并发症（新添加）
        if 'accompany' in item and item['accompany']:
            data['并发症'] = list(set([i for i in item['accompany'] if i[0] not in self.stop_words]))
        else:
            # 如果没有 'accompany' 字段，可以尝试从 attributes 中提取
            accompany_list = []
            for attr in attributes:
                if '并发症' in attr:
                    parts = attr.split('：')
                    if len(parts) == 2:
                        accompany_list += [i.strip() for i in parts[1].split('，') if i.strip()]
            data['并发症'] = accompany_list

        # 症状
        data['症状'] = list(set([i for i in item["symptom_info"][0] if i[0] not in self.stop_words]))

        # attributes 中其他属性
        for attr in attributes:
            attr_pair = attr.split('：')
            if len(attr_pair) == 2:
                key = attr_pair[0]
                value = attr_pair[1]
                data[key] = value

        # 检查
        inspects = item['inspect_info']
        jcs = []
        for inspect in inspects:
            jc_name = self.get_inspect(inspect)
            if jc_name:
                jcs.append(jc_name)
        data['检查'] = jcs

        # 食物
        food_info = item['food_info']
        if food_info:
            data['宜食'] = food_info['good']
            data['忌食'] = food_info['bad']
            data['推荐'] = food_info['recommand']

        # 药品
        drug_info = item['drug_info']
        data['药品推荐'] = list(set([i.split('(')[-1].replace(')','') for i in drug_info]))
        data['药品明细'] = drug_info

        # 数据字段英文映射及清洗
        data_modify = {}
        for attr, value in data.items():
            attr_en = self.key_dict.get(attr)
            if attr_en:
                data_modify[attr_en] = value
            if attr_en in ['yibao_status', 'get_prob', 'easy_get', 'get_way', "cure_lasttime", "cured_prob"]:
                data_modify[attr_en] = value.replace(' ','').replace('\t','')
            elif attr_en in ['cure_department', 'cure_way', 'common_drug']:
                data_modify[attr_en] = [i for i in value.split(' ') if i]
            elif attr_en in ['accompany']:
                accompany = [i for i in self.cuter.max_biward_cut(data_modify[attr_en]) if len(i) > 1]
                data_modify[attr_en] = accompany

        # 插入数据库
        try:
            self.db['medical'].insert_one(data_modify)
            count += 1
            print(count)
        except Exception as e:
            print(e)

    return

