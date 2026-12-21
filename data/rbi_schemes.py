"""Educational scheme catalogue extracted from the supplied InvestIQ project.

Rates and rule details are intentionally not hard-coded as current values.
Verify each scheme's latest terms on the linked official source.
"""

RBI_SCHEMES = [{'name': 'RBI Retail Direct',
  'icon': '🏦',
  'tag': 'ACCESS PLATFORM',
  'type': 'RBI investment platform',
  'description': 'A facility that allows individual investors to access eligible Government '
                 'Securities through an RBI-supported platform.',
  'risk': 'The platform is not itself an investment product. Risk depends on the security '
          'selected; sovereign securities have low credit risk, while market prices can change '
          'before maturity.',
  'liquidity': 'Depends on the security and market conditions; eligible securities may be '
               'available in the secondary market.',
  'best_for': 'Individuals who want direct access to Government Securities.',
  'how': 'Register for an RBI Retail Direct account and use the available primary-market or '
         'secondary-market facilities for eligible securities.',
  'official': 'https://rbiretaildirect.org.in/',
  'category': 'RBI / Government Securities'},
 {'name': 'Treasury Bills (T-Bills)',
  'icon': '📜',
  'tag': 'SHORT TERM',
  'type': 'Government of India security',
  'description': 'Short-term Government of India securities issued through auctions. They are '
                 'issued at a discount and redeemed at face value at maturity.',
  'risk': 'Generally low credit risk because they are obligations of the Government of India. '
          'Market-price risk can arise if sold before maturity.',
  'liquidity': 'Can be traded in the secondary market, subject to market conditions.',
  'best_for': 'Investors looking for short-term government-backed investment.',
  'how': 'Eligible retail investors can access Treasury Bills through RBI Retail Direct and other '
         'permitted channels.',
  'official': 'https://rbiretaildirect.org.in/',
  'category': 'RBI / Government Securities'},
 {'name': 'Government Securities (G-Secs)',
  'icon': '🏛️',
  'tag': 'SOVEREIGN DEBT',
  'type': 'Central Government security',
  'description': 'Marketable securities issued by the Central Government to borrow funds. '
                 'Coupon-bearing securities can provide periodic interest payments.',
  'risk': 'Low sovereign credit risk. Market prices can change when interest rates change, '
          'especially when selling before maturity.',
  'liquidity': 'Many G-Secs are tradable in the secondary market, although liquidity varies '
               'between securities.',
  'best_for': 'Investors seeking government-backed fixed-income exposure.',
  'how': 'Eligible retail investors can access applicable G-Secs through RBI Retail Direct and '
         'other authorised channels.',
  'official': 'https://rbiretaildirect.org.in/',
  'category': 'RBI / Government Securities'},
 {'name': 'State Government Securities (SDLs)',
  'icon': '🏢',
  'tag': 'STATE GOVERNMENT',
  'type': 'State Government security',
  'description': 'State Development Loans (SDLs) are marketable securities issued by State '
                 'Governments as part of their borrowing programmes.',
  'risk': 'Government-security credit characteristics apply, while market prices may fluctuate '
          'before maturity.',
  'liquidity': 'Secondary-market liquidity varies between individual securities and market '
               'conditions.',
  'best_for': 'Investors interested in government-security markets and state-government borrowing '
              'instruments.',
  'how': 'Eligible investors can access applicable SDLs through permitted primary or '
         'secondary-market mechanisms.',
  'official': 'https://rbiretaildirect.org.in/',
  'category': 'RBI / Government Securities'},
 {'name': 'Floating Rate Savings Bond 2020',
  'icon': '📈',
  'tag': 'FLOATING RATE',
  'type': 'Government of India savings bond',
  'description': 'A Government of India savings bond whose interest rate is linked to the National '
                 'Savings Certificate rate plus a specified spread.',
  'risk': 'Government-backed instrument; the interest rate is floating and maturity and '
          'premature-encashment rules apply.',
  'liquidity': 'Not freely tradable; premature encashment is subject to specified eligibility and '
               'conditions.',
  'best_for': 'Eligible investors seeking a government-backed savings instrument with a '
              'floating-rate mechanism.',
  'how': 'Check current eligibility, issuance status and purchase channels through official '
         'Government/RBI information.',
  'official': 'https://rbiretaildirect.org.in/',
  'category': 'RBI / Government Securities'},
 {'name': 'Public Provident Fund (PPF)',
  'icon': '🐷',
  'tag': 'LONG TERM SAVING',
  'type': 'Government small-savings scheme',
  'description': 'A long-term small-savings scheme designed to encourage disciplined savings under '
                 'Government small-savings rules.',
  'risk': 'Government-backed small-savings instrument; the applicable rate is notified by the '
          'Government.',
  'liquidity': 'Primarily a long-term product; withdrawals and premature closure are subject to '
               'applicable rules.',
  'best_for': 'People planning long-term savings and seeking a government-backed savings option.',
  'how': 'A PPF account can be opened through eligible banks or Post Office channels, subject to '
         'applicable rules.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'},
 {'name': 'Sukanya Samriddhi Account (SSA)',
  'icon': '👧',
  'tag': 'CHILD SAVINGS',
  'type': 'Government small-savings scheme',
  'description': 'A Government small-savings scheme designed for the savings needs of an eligible '
                 'girl child.',
  'risk': 'Government-backed small-savings instrument; interest is based on the rate notified by '
          'the Government.',
  'liquidity': 'Intended as a long-term savings product; withdrawals and closure are governed by '
               'scheme rules.',
  'best_for': 'Families planning long-term savings for the education or future needs of an '
              'eligible girl child.',
  'how': 'Eligible accounts can be opened through authorised Post Office and banking channels.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'},
 {'name': 'Senior Citizens Savings Scheme (SCSS)',
  'icon': '👴',
  'tag': 'SENIOR CITIZENS',
  'type': 'Government small-savings scheme',
  'description': 'A Government small-savings scheme designed primarily for eligible senior '
                 'citizens seeking a structured savings option.',
  'risk': 'Government-backed small-savings instrument; interest rates are notified by the '
          'Government.',
  'liquidity': 'Has a defined tenure; premature closure is subject to applicable conditions.',
  'best_for': 'Eligible senior citizens looking for a government-backed savings instrument.',
  'how': 'Eligible individuals can open an account through authorised banks or Post Office '
         'channels.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'},
 {'name': 'National Savings Certificate (NSC)',
  'icon': '📃',
  'tag': 'FIXED INCOME',
  'type': 'Government small-savings scheme',
  'description': 'A government-backed savings instrument designed for individuals seeking a '
                 'fixed-tenure small-savings option.',
  'risk': 'Government-backed small-savings instrument; the applicable interest rate is notified by '
          'the Government.',
  'liquidity': 'Designed for a defined maturity period; premature encashment is allowed only under '
               'specified conditions.',
  'best_for': 'Investors looking for a simple government-backed fixed-tenure savings product.',
  'how': 'NSC can be purchased through authorised Post Office channels subject to applicable '
         'rules.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'},
 {'name': 'Kisan Vikas Patra (KVP)',
  'icon': '🌱',
  'tag': 'GROWTH SAVINGS',
  'type': 'Government small-savings scheme',
  'description': 'A Government small-savings instrument designed to provide a structured savings '
                 'and maturity benefit.',
  'risk': 'Government-backed small-savings instrument; returns depend on the applicable '
          'Government-notified rate and rules.',
  'liquidity': 'Premature encashment is subject to applicable lock-in and scheme conditions.',
  'best_for': 'Individuals seeking a government-backed savings instrument with a predefined '
              'maturity structure.',
  'how': 'KVP is available through authorised Post Office channels subject to current rules.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'},
 {'name': 'National Savings Monthly Income Account (MIS)',
  'icon': '💰',
  'tag': 'MONTHLY INCOME',
  'type': 'Government small-savings scheme',
  'description': 'A small-savings scheme designed to provide periodic interest income.',
  'risk': 'Government-backed small-savings instrument; the applicable interest rate is notified by '
          'the Government.',
  'liquidity': 'Has a defined maturity period; premature closure is subject to applicable rules '
               'and conditions.',
  'best_for': 'Investors looking for a structured savings product with periodic interest income.',
  'how': 'Eligible investors can open the account through authorised Post Office channels.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'},
 {'name': 'National Savings Recurring Deposit (RD)',
  'icon': '📅',
  'tag': 'REGULAR SAVING',
  'type': 'Government small-savings scheme',
  'description': 'Allows investors to make regular deposits over the specified tenure instead of '
                 'investing a large amount at one time.',
  'risk': 'Government-backed small-savings instrument; the applicable interest rate is notified by '
          'the Government.',
  'liquidity': 'Intended for regular savings over its specified tenure; premature withdrawal is '
               'subject to applicable rules.',
  'best_for': 'People who prefer disciplined monthly or periodic saving.',
  'how': 'Eligible investors can open a National Savings Recurring Deposit through authorised Post '
         'Office channels.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'},
 {'name': 'National Savings Time Deposit (TD)',
  'icon': '⏳',
  'tag': 'FIXED TENURE',
  'type': 'Government small-savings scheme',
  'description': 'A fixed-tenure Government small-savings product available for specified deposit '
                 'periods.',
  'risk': 'Government-backed small-savings instrument; interest rates are notified by the '
          'Government.',
  'liquidity': 'The deposit has a specified tenure; premature withdrawal is subject to applicable '
               'rules and conditions.',
  'best_for': 'Investors who prefer a structured fixed-tenure savings option.',
  'how': 'Eligible investors can open a National Savings Time Deposit through authorised Post '
         'Office channels.',
  'official': 'https://dea.gov.in/budget-division/477',
  'category': 'Small Savings'}]
