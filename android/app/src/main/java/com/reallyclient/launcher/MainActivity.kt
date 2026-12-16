package com.reallyclient.launcher

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val Ice = Color(0xFF67B7FF)
private val Night = Color(0xFF071426)
private val Panel = Color(0xFF10243D)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { ReallyClientHome() }
    }
}

@Composable
fun ReallyClientHome() {
    MaterialTheme(colorScheme = darkColorScheme(
        primary = Ice,
        background = Night,
        surface = Panel
    )) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .background(Brush.verticalGradient(listOf(Color(0xFF102B4A), Night)))
                .padding(20.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp)
        ) {
            Spacer(Modifier.height(18.dp))
            Text("REALLY", color = Color.White, fontSize = 34.sp, fontWeight = FontWeight.Black)
            Text("CLIENT", color = Ice, fontSize = 34.sp, fontWeight = FontWeight.Black)
            Text("ICE BLUE EDITION  •  ANDROID", color = Color(0xFF9BB9D8), fontSize = 11.sp)
            Spacer(Modifier.height(12.dp))
            Card(colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(20.dp)) {
                Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Minecraft Java", color = Color.White, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                    Text("Выбор версии и загрузчика появится после подключения движка Millida.", color = Color(0xFFB7CBE0))
                    Text("Версия: ещё не выбрана", color = Ice)
                }
            }
            Button(
                onClick = { },
                modifier = Modifier.fillMaxWidth().height(54.dp),
                shape = RoundedCornerShape(16.dp)
            ) { Text("ЗАПУСТИТЬ", fontWeight = FontWeight.Bold) }
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                FeatureCard("Моды", "Установка модов", Modifier.weight(1f))
                FeatureCard("Ресурсы", "Паки и шейдеры", Modifier.weight(1f))
            }
            FeatureCard("Управление", "Редактор экранных кнопок", Modifier.fillMaxWidth())
            Spacer(Modifier.weight(1f))
            Text("REALLY CLIENT • ранняя сборка 0.1.0", color = Color(0xFF6F8BA8), fontSize = 11.sp, modifier = Modifier.align(Alignment.CenterHorizontally))
        }
    }
}

@Composable
private fun FeatureCard(title: String, subtitle: String, modifier: Modifier = Modifier) {
    Card(modifier = modifier, colors = CardDefaults.cardColors(containerColor = Panel), shape = RoundedCornerShape(16.dp)) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
            Text(title, color = Ice, fontWeight = FontWeight.Bold)
            Text(subtitle, color = Color(0xFFB7CBE0), fontSize = 12.sp)
        }
    }
}
