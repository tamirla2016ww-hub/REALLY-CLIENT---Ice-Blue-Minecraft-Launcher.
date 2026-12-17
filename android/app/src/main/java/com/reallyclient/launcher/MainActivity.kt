package com.reallyclient.launcher

import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Ice = Color(0xFF27C8FF)
private val Cyan = Color(0xFF75E7FF)
private val Night = Color(0xFF030B20)
private val Deep = Color(0xFF061A3B)
private val Panel = Color(0xCC092958)
private val Muted = Color(0xFF9CC9ED)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(3, 11, 32)
        window.navigationBarColor = android.graphics.Color.rgb(3, 11, 32)
        setContent { FrozenApp() }
    }
}

private enum class Page(val title: String, val icon: androidx.compose.ui.graphics.vector.ImageVector) {
    HOME("Главная", Icons.Filled.Home),
    BUILDS("Сборки", Icons.Filled.ViewInAr),
    MODS("Моды", Icons.Filled.Extension),
    PACKS("Ресурспаки", Icons.Filled.Collections),
    SHADERS("Шейдеры", Icons.Filled.AutoAwesome),
    SETTINGS("Настройки", Icons.Filled.Settings),
    ABOUT("О нас", Icons.Filled.Info)
}

@Composable
private fun FrozenApp() {
    var page by remember { mutableStateOf(Page.HOME) }
    var notice by remember { mutableStateOf("Готов к настройке!") }
    MaterialTheme(colorScheme = darkColorScheme(primary = Ice, background = Night, surface = Panel)) {
        BoxWithConstraints(
            Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(Color(0xFF082C62), Night, Color(0xFF020817))))
        ) {
            val wide = maxWidth >= 700.dp
            if (wide) {
                Row(Modifier.fillMaxSize().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Sidebar(page, { page = it }, Modifier.width(190.dp).fillMaxHeight())
                    Column(Modifier.weight(1f).fillMaxHeight()) {
                        TopBar()
                        PageContent(page, { page = it }, { notice = it }, Modifier.weight(1f))
                        StatusBar(notice)
                    }
                }
            } else {
                Column(Modifier.fillMaxSize()) {
                    TopBar()
                    PageContent(page, { page = it }, { notice = it }, Modifier.weight(1f))
                    NavigationBar(containerColor = Color(0xFF041633), contentColor = Cyan) {
                        listOf(Page.HOME, Page.BUILDS, Page.MODS, Page.PACKS, Page.SETTINGS).forEach { item ->
                            NavigationBarItem(
                                selected = page == item,
                                onClick = { page = item },
                                icon = { Icon(item.icon, contentDescription = item.title) },
                                label = { Text(item.title, fontSize = 9.sp, maxLines = 1) },
                                colors = NavigationBarItemDefaults.colors(selectedIconColor = Cyan, selectedTextColor = Cyan, indicatorColor = Color(0xFF104D91), unselectedIconColor = Muted)
                            )
                        }
                    }
                    StatusBar(notice)
                }
            }
        }
    }
}

@Composable
private fun TopBar() {
    Row(
        Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        FrostMark(42)
        Spacer(Modifier.width(10.dp))
        Column {
            Text("FROZEN", color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Black, letterSpacing = 1.5.sp)
            Text("MINECRAFT LAUNCHER", color = Cyan, fontSize = 10.sp, letterSpacing = 2.sp)
        }
        Spacer(Modifier.weight(1f))
        Icon(Icons.Filled.AcUnit, contentDescription = null, tint = Ice, modifier = Modifier.size(25.dp))
    }
}

@Composable
private fun Sidebar(page: Page, onPage: (Page) -> Unit, modifier: Modifier = Modifier) {
    Column(modifier.background(Color(0xCC041633), RoundedCornerShape(22.dp)).border(1.dp, Color(0xFF1478C9), RoundedCornerShape(22.dp)).padding(12.dp)) {
        Spacer(Modifier.height(12.dp))
        FrostMark(88, Modifier.align(Alignment.CenterHorizontally))
        Text("FROZEN", color = Cyan, fontSize = 20.sp, fontWeight = FontWeight.Black, modifier = Modifier.align(Alignment.CenterHorizontally))
        Spacer(Modifier.height(24.dp))
        Page.values().forEach { item ->
            Row(
                Modifier.fillMaxWidth().padding(vertical = 4.dp).background(if (page == item) Brush.horizontalGradient(listOf(Color(0xFF087DDF), Color(0xFF0B3970))) else Brush.horizontalGradient(listOf(Color.Transparent, Color.Transparent)), RoundedCornerShape(14.dp)).clickable { onPage(item) }.padding(12.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Icon(item.icon, null, tint = if (page == item) Color.White else Muted)
                Spacer(Modifier.width(12.dp))
                Text(item.title, color = if (page == item) Color.White else Muted, fontWeight = if (page == item) FontWeight.Bold else FontWeight.Medium)
            }
        }
        Spacer(Modifier.weight(1f))
        FrostPanel(Modifier.fillMaxWidth()) {
            Text("❄ Frozen", color = Color.White, fontWeight = FontWeight.Bold)
            Text("Аккаунт: Player", color = Cyan, fontSize = 12.sp)
        }
    }
}

@Composable
private fun PageContent(page: Page, navigate: (Page) -> Unit, notify: (String) -> Unit, modifier: Modifier = Modifier) {
    LazyColumn(modifier.fillMaxWidth(), contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        if (page == Page.HOME) {
            item { HeroBanner() }
            item {
                Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
                    FrostPanel(Modifier.weight(1f)) {
                        Text("❄ Frozen 1.21.11", color = Color.White, fontSize = 18.sp, fontWeight = FontWeight.Bold)
                        Text("Fabric  •  Визуалы  •  FPS Booster  •  PvP", color = Cyan, fontSize = 11.sp)
                    }
                    Button(onClick = { notify("Кнопка запуска готова в интерфейсе; подключение игрового запуска ещё нужно проверить.") }, modifier = Modifier.height(66.dp), colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF087FEA)), shape = RoundedCornerShape(16.dp)) {
                        Icon(Icons.Filled.PlayArrow, null, modifier = Modifier.size(24.dp))
                        Text(" Играть", fontSize = 18.sp, fontWeight = FontWeight.Black)
                    }
                }
            }
            item {
                Text("ВОЗМОЖНОСТИ", color = Cyan, fontSize = 13.sp, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    FeatureCard("FPS Booster", "Меньше лагов", Icons.Filled.Bolt, Modifier.weight(1f)) { notify("Раздел FPS Booster выбран.") }
                    FeatureCard("PvP Visuals", "Эффекты и HUD", Icons.Filled.AutoAwesome, Modifier.weight(1f)) { navigate(Page.MODS) }
                }
            }
            item {
                Row(horizontalArrangement = Arrangement.spacedBy(9.dp)) {
                    FeatureCard("Анимации", "Следы и эффекты", Icons.Filled.AutoMode, Modifier.weight(1f)) { navigate(Page.MODS) }
                    FeatureCard("Сборки", "Управление версиями", Icons.Filled.ViewInAr, Modifier.weight(1f)) { navigate(Page.BUILDS) }
                }
            }
            item { FrostPanel(Modifier.fillMaxWidth()) {
                Text("Популярные сборки", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 18.sp)
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    BuildChip("Frozen PvP", "1.21.11", Modifier.weight(1f))
                    BuildChip("Frozen Visuals", "1.21.11", Modifier.weight(1f))
                    BuildChip("Frozen FPS", "1.21.11", Modifier.weight(1f))
                }
            } }
        } else {
            item {
                Text(page.title.uppercase(), color = Color.White, fontSize = 25.sp, fontWeight = FontWeight.Black)
                Text("FROZEN CLIENT  •  1.21.11 FABRIC", color = Cyan, fontSize = 11.sp)
            }
            when (page) {
                Page.BUILDS -> item { FrostPanel(Modifier.fillMaxWidth()) {
                    Text("Frozen 1.21.11", color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Text("Fabric • Основная сборка", color = Cyan)
                    Text("Здесь будет список установленных сборок и управление ими.", color = Muted, fontSize = 13.sp)
                } }
                Page.MODS -> item { FrostPanel(Modifier.fillMaxWidth()) {
                    Text("Управление модами", color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Text("Здесь будет список модов, переключатели и перенос между сборками.", color = Muted, fontSize = 13.sp)
                    Button(onClick = { notify("Выбран раздел модов. Подключение файлового менеджера — следующий этап.") }) { Text("Открыть моды") }
                } }
                Page.PACKS -> item { EmptyPanel("Ресурспаки", "Добавление и включение .zip ресурс-паков.") }
                Page.SHADERS -> item { EmptyPanel("Шейдеры", "Список шейдеров и управление ими.") }
                Page.SETTINGS -> item { EmptyPanel("Настройки Frozen", "Память Java, версия Minecraft, оформление и управление.") }
                Page.ABOUT -> item { EmptyPanel("Frozen Launcher", "Ice Blue Edition • Android • Minecraft Java") }
                else -> Unit
            }
        }
    }
}

@Composable
private fun HeroBanner() {
    Box(
        Modifier.fillMaxWidth().heightIn(min = 170.dp).background(Brush.linearGradient(listOf(Color(0xFF0756A8), Color(0xFF061A43), Color(0xFF087BC6))), RoundedCornerShape(22.dp)).border(1.dp, Ice, RoundedCornerShape(22.dp)).padding(20.dp)
    ) {
        Column(Modifier.align(Alignment.CenterStart).fillMaxWidth(0.78f)) {
            Text("❄ FROZEN", color = Color.White, fontSize = 35.sp, fontWeight = FontWeight.Black, letterSpacing = 1.sp)
            Text("ИГРАЙ. НАСТРАИВАЙ. ПОБЕЖДАЙ.", color = Cyan, fontSize = 14.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(8.dp))
            Text("Лучший ледяной интерфейс для Minecraft Java", color = Color.White, fontSize = 12.sp)
        }
        FrostMark(76, Modifier.align(Alignment.CenterEnd))
    }
}

@Composable
private fun FeatureCard(title: String, subtitle: String, icon: androidx.compose.ui.graphics.vector.ImageVector, modifier: Modifier = Modifier, onClick: () -> Unit) {
    Column(modifier.shadow(8.dp, RoundedCornerShape(16.dp)).background(Brush.verticalGradient(listOf(Color(0xFF0B3D7B), Color(0xFF071B3D))), RoundedCornerShape(16.dp)).border(1.dp, Color(0xFF168DEB), RoundedCornerShape(16.dp)).clickable(onClick = onClick).padding(12.dp)) {
        Icon(icon, null, tint = Cyan, modifier = Modifier.size(28.dp))
        Spacer(Modifier.height(8.dp))
        Text(title, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 13.sp)
        Text(subtitle, color = Muted, fontSize = 10.sp)
    }
}

@Composable
private fun FrostPanel(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Column(modifier.background(Brush.verticalGradient(listOf(Color(0xE6103D75), Color(0xE6061C40))), RoundedCornerShape(18.dp)).border(1.dp, Color(0xFF147AC7), RoundedCornerShape(18.dp)).padding(14.dp), verticalArrangement = Arrangement.spacedBy(7.dp), content = content)
}

@Composable
private fun FrostMark(size: Int, modifier: Modifier = Modifier) {
    Box(modifier.size(size.dp).background(Color(0xFF082B59), RoundedCornerShape(18.dp)).border(1.dp, Ice, RoundedCornerShape(18.dp)), contentAlignment = Alignment.Center) {
        Icon(Icons.Filled.AcUnit, null, tint = Cyan, modifier = Modifier.fillMaxSize(0.68f))
    }
}

@Composable
private fun BuildChip(name: String, version: String) {
    Column(Modifier.weight(1f).background(Color(0xFF092957), RoundedCornerShape(12.dp)).border(1.dp, Color(0xFF126CC0), RoundedCornerShape(12.dp)).padding(8.dp), horizontalAlignment = Alignment.CenterHorizontally) {
        FrostMark(34)
        Text(name, color = Color.White, fontSize = 10.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center)
        Text(version, color = Cyan, fontSize = 10.sp)
    }
}

@Composable
private fun EmptyPanel(title: String, detail: String) {
    FrostPanel(Modifier.fillMaxWidth()) {
        Text(title, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 19.sp)
        Text(detail, color = Muted, fontSize = 13.sp)
        Text("Раздел интерфейса создан. Реальное управление файлами подключается отдельно.", color = Cyan, fontSize = 11.sp)
    }
}

@Composable
private fun StatusBar(status: String) {
    Row(Modifier.fillMaxWidth().background(Color(0xFF04152F)).padding(horizontal = 14.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(Icons.Filled.Circle, null, tint = Color(0xFF36E98A), modifier = Modifier.size(9.dp))
        Spacer(Modifier.width(8.dp))
        Text(status, color = Color(0xFF72ECA9), fontSize = 10.sp, maxLines = 1)
        Spacer(Modifier.weight(1f))
        Text("FROZEN v2.0", color = Cyan, fontSize = 10.sp, fontWeight = FontWeight.Bold)
    }
}
