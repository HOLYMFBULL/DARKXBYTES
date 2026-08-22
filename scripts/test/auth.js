import { verifyTelegramWebAppData, getSupabase, json } from './utils.js';
import { signJWT } from './jwt.js';

export async function handleAuth(request, env) {
  if (request.method !== 'POST') return json({ error: 'Method Not Allowed' }, 405);
  
  const { initData } = await request.json();
  if (!initData) return json({ error: 'Missing initData' }, 400);

  try {
    const tgUser = await verifyTelegramWebAppData(initData, env.TELEGRAM_BOT_TOKEN);
    
    // Local development preview bypass
    if (!env.TELEGRAM_BOT_TOKEN && new URLSearchParams(initData).get('hash') === 'mockhash') {
      const mockUser = { id: 'mock-uuid', telegram_id: tgUser.id, role: 'owner', first_name: tgUser.first_name, username: tgUser.username, photo_url: tgUser.photo_url };
      const token = env.SUPABASE_JWT_SECRET ? await signJWT({
        role: "authenticated",
        aud: "authenticated",
        sub: mockUser.id,
        exp: Math.floor(Date.now() / 1000) + (60 * 60 * 24),
        user_role: mockUser.role
      }, env.SUPABASE_JWT_SECRET) : 'mock-token';

      return json({ 
        user: mockUser,
        supabase: {
          url: env.SUPABASE_URL || 'https://placeholder.supabase.co',
          anon_key: env.SUPABASE_ANON_KEY || 'placeholder',
          token
        }
      });
    }

    const supabase = getSupabase(env);
    
    const { data: user, error } = await supabase
      .from('users')
      .upsert({
        telegram_id: tgUser.id,
        username: tgUser.username,
        first_name: tgUser.first_name,
        photo_url: tgUser.photo_url,
        last_seen_at: new Date().toISOString()
      }, { onConflict: 'telegram_id' })
      .select('id, telegram_id, status, role')
      .single();

    if (error) return json({ error: 'Internal error', details: error }, 500);
    if (user.status !== 'active') return json({ error: 'Account disabled' }, 403);

    let role = user.role || 'user';
    if (tgUser.id.toString() === env.OWNER_TELEGRAM_ID) {
      role = 'owner';
    }

    const payload = {
      role: "authenticated",
      aud: "authenticated",
      sub: user.id,
      exp: Math.floor(Date.now() / 1000) + (60 * 60 * 24),
      user_role: role
    };

    let token = null;
    if (env.SUPABASE_JWT_SECRET) {
      token = await signJWT(payload, env.SUPABASE_JWT_SECRET);
    }

    return json({ 
      user: { id: user.id, telegram_id: user.telegram_id, role, first_name: tgUser.first_name, username: tgUser.username, photo_url: tgUser.photo_url },
      supabase: {
        url: env.SUPABASE_URL || '',
        anon_key: env.SUPABASE_ANON_KEY || '',
        token
      }
    });

  } catch (err) {
    return json({ error: 'Invalid Telegram data' }, 401);
  }
}
